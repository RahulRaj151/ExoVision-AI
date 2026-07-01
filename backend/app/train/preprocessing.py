import os
import io
# pyrefly: ignore [missing-import]
import numpy as np
import pandas as pd
from typing import Tuple, Union
from scipy.ndimage import median_filter
from astropy.io import fits
import logging

logger = logging.getLogger(__name__)

def load_lightcurve(file_input: Union[str, bytes], filename: str = "") -> pd.DataFrame:
    """
    Loads a light curve from a CSV or FITS file.
    
    Parameters:
        file_input: Absolute file path (str) or binary file contents (bytes).
        filename: Optional filename to identify the format (CSV or FITS).
        
    Returns:
        pd.DataFrame: DataFrame with columns 'time' and 'flux'.
    """
    # Detect file type from filename extension
    ext = ""
    if isinstance(file_input, str):
        ext = os.path.splitext(file_input)[1].lower()
    elif filename:
        ext = os.path.splitext(filename)[1].lower()
        
    if ext in ['.fits', '.fit']:
        logger.info(f"Loading FITS light curve from {filename if filename else 'bytes'}...")
        try:
            # Handle bytes vs filepath
            if isinstance(file_input, bytes):
                hdul = fits.open(io.BytesIO(file_input))
            else:
                hdul = fits.open(file_input)
                
            with hdul:
                # Extension 1 contains the lightcurve table for Kepler/TESS
                data = hdul[1].data
                cols = [c.name.upper() for c in hdul[1].columns]
                
                # Identify time column
                time_col = None
                for tc in ['TIME', 'MJD', 'BJD', 'TJD']:
                    if tc in cols:
                        time_col = tc
                        break
                        
                # Identify flux column (PDCSAP is preferred over SAP for pre-cleaned stellar variability)
                flux_col = None
                for fc in ['PDCSAP_FLUX', 'SAP_FLUX', 'FLUX', 'INTENSITY']:
                    if fc in cols:
                        flux_col = fc
                        break
                        
                if not time_col or not flux_col:
                    raise ValueError(f"Could not identify TIME or FLUX columns in FITS table. Available: {cols}")
                    
                times = np.array(data[time_col], dtype=float)
                fluxes = np.array(data[flux_col], dtype=float)
                
                df = pd.DataFrame({'time': times, 'flux': fluxes})
        except Exception as e:
            logger.error(f"FITS loading failed: {str(e)}")
            raise ValueError(f"Failed to parse FITS file: {str(e)}")
    else:
        # Load CSV / text
        logger.info(f"Loading CSV/TXT light curve...")
        try:
            if isinstance(file_input, bytes):
                df = pd.read_csv(io.BytesIO(file_input))
            else:
                df = pd.read_csv(file_input)
                
            # Clean column names
            df.columns = [str(c).strip().lower() for c in df.columns]
            
            # Map columns
            time_col = next((c for c in ['time', 't', 'bjd', 'tjd'] if c in df.columns), None)
            flux_col = next((c for c in ['flux', 'f', 'sap_flux', 'pdcsap_flux'] if c in df.columns), None)
            
            if not time_col or not flux_col:
                # Fallback to first two numeric columns
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                if len(numeric_cols) >= 2:
                    time_col, flux_col = numeric_cols[0], numeric_cols[1]
                else:
                    raise ValueError("Could not find numeric time and flux columns in CSV.")
                    
            df = df.rename(columns={time_col: 'time', flux_col: 'flux'})
            df = df[['time', 'flux']]
        except Exception as e:
            logger.error(f"CSV loading failed: {str(e)}")
            raise ValueError(f"Failed to parse CSV file: {str(e)}")
            
    return df

def clean_and_normalize(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans the light curve:
    1. Removes NaN values
    2. Sorts by time
    3. Median-normalizes the flux
    """
    df = df.dropna().copy()
    df = df.sort_values('time').reset_index(drop=True)
    if len(df) == 0:
        raise ValueError("Light curve is empty after dropping NaN values.")
        
    median_flux = np.median(df['flux'])
    if median_flux <= 0:
        median_flux = 1.0  # Avoid division by zero
    df['flux'] = df['flux'] / median_flux
    return df

def remove_outliers(df: pd.DataFrame, sigma: float = 5.0) -> pd.DataFrame:
    """
    Removes extreme outliers using sigma clipping relative to a rolling/median trend.
    """
    flux = df['flux'].values
    median_val = np.median(flux)
    mad = np.median(np.abs(flux - median_val)) # Median Absolute Deviation
    if mad == 0:
        mad = np.std(flux)
    if mad == 0:
        mad = 1.0
        
    # Standard deviation estimate from MAD
    std_est = 1.4826 * mad
    
    # Clip outliers beyond N sigma
    mask = np.abs(flux - median_val) < (sigma * std_est)
    
    # Also clip negative spikes that are completely non-physical (e.g. flux drops to 0)
    mask = mask & (flux > 0.1)
    
    return df[mask].reset_index(drop=True)

def detrend_light_curve(time: np.ndarray, flux: np.ndarray, window_size_days: float = 0.5) -> Tuple[np.ndarray, np.ndarray]:
    """
    Detrends the light curve to remove long-term stellar variations using a rolling median filter.
    Returns:
        detrended_flux (centered at 1.0)
        trend (estimated stellar activity)
    """
    # Estimate time difference
    dt = np.median(np.diff(time))
    if dt <= 0:
        dt = 0.02
        
    # Window size in points
    window_len = int(window_size_days / dt)
    if window_len % 2 == 0:
        window_len += 1
    window_len = max(9, window_len)
    
    # Use scipy median filter
    trend = median_filter(flux, size=window_len, mode='reflect')
    
    # Avoid division by zero
    trend = np.where(trend <= 0, 1.0, trend)
    detrended_flux = flux / trend
    
    return detrended_flux, trend

def resample_lightcurve(time: np.ndarray, flux: np.ndarray, num_points: int = 1000) -> Tuple[np.ndarray, np.ndarray]:
    """
    Resamples or interpolates the light curve to a fixed length.
    Required for CNN model training.
    """
    if len(time) == 0:
        return np.linspace(0, 10, num_points), np.ones(num_points)
        
    new_time = np.linspace(time.min(), time.max(), num_points)
    new_flux = np.interp(new_time, time, flux)
    return new_time, new_flux

def preprocess_light_curve(file_input: Union[str, bytes], filename: str = "", resample_points: int = 1000) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Full preprocessing pipeline.
    Returns:
        clean_time, detrended_flux, trend
    """
    df = load_lightcurve(file_input, filename)
    df = clean_and_normalize(df)
    df = remove_outliers(df)
    
    times = df['time'].values
    fluxes = df['flux'].values
    
    detrended_flux, trend = detrend_light_curve(times, fluxes)
    
    return times, detrended_flux, trend

def phase_fold(times: np.ndarray, fluxes: np.ndarray, period: float, epoch: float) -> Tuple[np.ndarray, np.ndarray]:
    """
    Folds the light curve at the specified period and epoch (transit midpoint).
    Phase is mapped from -0.5 to 0.5 where 0.0 is the transit midpoint.
    """
    phase = ((times - epoch) / period) % 1.0
    phase = np.where(phase > 0.5, phase - 1.0, phase)
    
    sort_idx = np.argsort(phase)
    return phase[sort_idx], fluxes[sort_idx]
