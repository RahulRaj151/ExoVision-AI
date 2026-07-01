import pandas as pd
import numpy as np
import io
import os
from typing import Tuple, Dict, Any, List
from app.core.logging_config import logger

class DataProcessingService:
    @staticmethod
    def parse_file(file_content: bytes, filename: str) -> pd.DataFrame:
        """
        Parses CSV, JSON, TXT, or FITS light curve files.
        Detects headers, column names and cleans values.
        """
        ext = os.path.splitext(filename)[1].lower()
        
        try:
            if ext in ['.fits', '.fit']:
                from astropy.io import fits
                with fits.open(io.BytesIO(file_content)) as hdul:
                    # Extension 1 typically holds the TESS/Kepler lightcurve table
                    data = hdul[1].data
                    cols = [c.name.upper() for c in hdul[1].columns]
                    
                    time_col = next((tc for tc in ['TIME', 'MJD', 'BJD', 'TJD'] if tc in cols), None)
                    flux_col = next((fc for fc in ['PDCSAP_FLUX', 'SAP_FLUX', 'FLUX', 'INTENSITY'] if fc in cols), None)
                    
                    if not time_col or not flux_col:
                        raise ValueError(f"Could not identify TIME or FLUX columns in FITS. Columns: {cols}")
                        
                    times = np.array(data[time_col], dtype=float)
                    fluxes = np.array(data[flux_col], dtype=float)
                    df = pd.DataFrame({'time': times, 'flux': fluxes})
            elif ext == '.json':
                df = pd.read_json(io.BytesIO(file_content))
            elif ext in ['.csv', '.txt']:
                # Detect separator
                sample = file_content[:5000].decode('utf-8', errors='ignore')
                sep = ','
                if '\t' in sample:
                    sep = '\t'
                elif ';' in sample:
                    sep = ';'
                elif ',' not in sample and ' ' in sample:
                    # whitespace delimited
                    sep = r'\s+'
                
                # Check for commented header lines (like in Kepler data)
                skiprows = 0
                lines = sample.split('\n')
                for line in lines:
                    if line.strip().startswith('#'):
                        skiprows += 1
                    else:
                        break
                
                df = pd.read_csv(
                    io.BytesIO(file_content),
                    sep=sep,
                    skiprows=skiprows,
                    engine='python'
                )
            else:
                raise ValueError("Unsupported file extension. Only CSV, TXT, JSON, and FITS are supported.")
            
            # Post-processing: clean column names
            df.columns = [str(c).strip().lower() for c in df.columns]
            
            # Map standard columns
            time_cols = ['time', 't', 'bjd', 'cadenceno', 'cadence']
            flux_cols = ['flux', 'f', 'sap_flux', 'pdcsap_flux', 'intensity']
            
            time_col = None
            flux_col = None
            
            for tc in time_cols:
                if tc in df.columns:
                    time_col = tc
                    break
            
            for fc in flux_cols:
                if fc in df.columns:
                    flux_col = fc
                    break
            
            # If standard columns not found, use first two numeric columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            
            if not time_col:
                if len(numeric_cols) > 0:
                    time_col = numeric_cols[0]
                else:
                    raise ValueError("Could not find a numeric time column.")
            
            if not flux_col:
                if len(numeric_cols) > 1:
                    flux_col = numeric_cols[1]
                elif len(numeric_cols) == 1:
                    # Duplicate or use index?
                    df['flux'] = 1.0
                    flux_col = 'flux'
                else:
                    raise ValueError("Could not find a numeric flux column.")
            
            # Standardize df to 'time' and 'flux'
            df = df.rename(columns={time_col: 'time', flux_col: 'flux'})
            df = df[['time', 'flux']].dropna()
            
            # Sort by time
            df = df.sort_values(by='time').reset_index(drop=True)
            
            if df.empty:
                raise ValueError("Parsed file contains no valid numeric data points.")
                
            return df
            
        except Exception as e:
            logger.error(f"Error parsing file {filename}: {str(e)}")
            raise ValueError(f"Failed to parse light curve file: {str(e)}")

    @staticmethod
    def get_summary(df: pd.DataFrame, columns_found: List[str]) -> Dict[str, Any]:
        """
        Calculates summary statistics of the light curve data.
        """
        time_span = float(df['time'].max() - df['time'].min())
        mean_flux = float(df['flux'].mean())
        std_flux = float(df['flux'].std())
        
        return {
            "observations_count": len(df),
            "duration_days": time_span,
            "mean_flux": mean_flux,
            "std_dev_flux": std_flux,
            "columns_found": columns_found
        }

    @staticmethod
    def detrend_light_curve(df: pd.DataFrame, window_size_days: float = 0.5) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detrends the light curve using a median filter to remove long-term stellar variability.
        Returns detrended flux (centered around 1.0) and the trend flux itself.
        """
        times = df['time'].values
        fluxes = df['flux'].values
        
        # Estimate average time interval between observations
        time_diffs = np.diff(times)
        if len(time_diffs) == 0:
            avg_interval = 0.02  # fallback
        else:
            avg_interval = np.median(time_diffs)
            
        if avg_interval <= 0:
            avg_interval = 0.02
            
        # Window size in points
        window_points = int(window_size_days / avg_interval)
        if window_points % 2 == 0:
            window_points += 1
        window_points = max(5, window_points) # minimum window size
        
        # Simple rolling median filter using pandas
        rolling_median = pd.Series(fluxes).rolling(window=window_points, center=True, min_periods=1).median().values
        
        # Normalize: detrended flux = flux / trend
        detrended = fluxes / rolling_median
        
        return detrended, rolling_median

    @staticmethod
    def phase_fold(times: np.ndarray, fluxes: np.ndarray, period: float, epoch: float) -> Tuple[np.ndarray, np.ndarray]:
        """
        Folds the light curve at the specified period and epoch (transit midpoint).
        Phase is mapped from -0.5 to 0.5 where 0.0 is the transit midpoint.
        """
        # Calculate phase: (Time - Epoch) / Period
        # Take fractional part and shift to -0.5 to 0.5
        phase = ((times - epoch) / period) % 1.0
        phase = np.where(phase > 0.5, phase - 1.0, phase)
        
        # Sort by phase for clean plotting
        sort_idx = np.argsort(phase)
        return phase[sort_idx], fluxes[sort_idx]
        
    @staticmethod
    def generate_transit_model(phases: np.ndarray, period: float, depth_ppm: float, duration_hours: float) -> np.ndarray:
        """
        Generates a simplified box-shaped or trapezoidal transit model fit for visualization.
        """
        depth_fraction = depth_ppm / 1e6
        duration_days = duration_hours / 24.0
        duration_phase = duration_days / period
        
        # Standard model base is 1.0
        model = np.ones_like(phases)
        
        # Draw a trapezoidal transit dip
        ingress_width = duration_phase * 0.1  # 10% of duration is ingress/egress
        t_half = duration_phase / 2.0
        
        for i, phase in enumerate(phases):
            abs_phase = abs(phase)
            if abs_phase < (t_half - ingress_width):
                # Full transit bottom
                model[i] = 1.0 - depth_fraction
            elif abs_phase < t_half:
                # Ingress / Egress ramp
                fraction = (t_half - abs_phase) / ingress_width
                model[i] = 1.0 - (depth_fraction * fraction)
            else:
                # Out of transit
                model[i] = 1.0
                
        return model
