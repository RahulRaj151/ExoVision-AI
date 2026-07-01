import os
import numpy as np
import pandas as pd
import logging
from app.core.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def generate_synthetic_lightcurve(lc_type: str, num_points: int = 1000, seed: int = 42) -> pd.DataFrame:
    """
    Generates a high-fidelity synthetic light curve with realistic astrophysical features.
    
    Parameters:
        lc_type (str): One of 'Planet Transit', 'Binary Eclipse', 'Blend', 'Variable Star', 'Noise'.
        num_points (int): Number of observations.
        seed (int): Random seed for reproducibility.
        
    Returns:
        pd.DataFrame: Columns 'time' and 'flux'.
    """
    rng = np.random.default_rng(seed)
    time = np.linspace(0, 10, num_points)
    
    # Base flux is centered around 1.0 (normalized)
    flux = np.ones(num_points)
    
    # 1. Stellar variability (low frequency sinusoidal oscillations)
    variability_amp = rng.uniform(0.0005, 0.002)
    variability_freq = rng.uniform(0.5, 2.0)
    flux += variability_amp * np.sin(2 * np.pi * variability_freq * time)
    
    # 2. Add signal based on class
    if lc_type == 'Planet Transit':
        # Single planet transit: periodic box/trapezoidal dips
        period = rng.uniform(2.0, 4.0)
        epoch = rng.uniform(0.1, 1.0)
        depth = rng.uniform(0.005, 0.015) # 5000 to 15000 ppm
        duration = rng.uniform(0.15, 0.3)
        
        # Calculate phase
        phase = ((time - epoch) / period) % 1.0
        # In transit condition (centered at phase 0)
        phase_centered = np.where(phase > 0.5, phase - 1.0, phase)
        in_transit = np.abs(phase_centered) < (duration / (2 * period))
        
        # Apply transit dip
        flux[in_transit] -= depth
        
    elif lc_type == 'Binary Eclipse':
        # Eclipsing Binary: primary and secondary eclipses
        period = rng.uniform(3.0, 5.0)
        epoch = rng.uniform(0.1, 1.0)
        primary_depth = rng.uniform(0.03, 0.08) # 30000 to 80000 ppm (deep)
        secondary_depth = primary_depth * rng.uniform(0.2, 0.5) # secondary eclipse is shallower
        duration = rng.uniform(0.2, 0.4)
        
        # Phase folding
        phase = ((time - epoch) / period) % 1.0
        
        # Primary eclipse at phase = 0
        phase_p = np.where(phase > 0.5, phase - 1.0, phase)
        in_primary = np.abs(phase_p) < (duration / (2 * period))
        flux[in_primary] -= primary_depth
        
        # Secondary eclipse at phase = 0.5
        phase_s = phase - 0.5
        phase_s = np.where(phase_s > 0.5, phase_s - 1.0, phase_s)
        phase_s = np.where(phase_s < -0.5, phase_s + 1.0, phase_s)
        in_secondary = np.abs(phase_s) < (duration / (2 * period))
        flux[in_secondary] -= secondary_depth
        
    elif lc_type == 'Blend':
        # Background blend: very shallow transit-like dips
        period = rng.uniform(1.5, 3.5)
        epoch = rng.uniform(0.1, 1.0)
        depth = rng.uniform(0.0003, 0.001) # very shallow, ~300 to 1000 ppm
        duration = rng.uniform(0.1, 0.2)
        
        phase = ((time - epoch) / period) % 1.0
        phase_centered = np.where(phase > 0.5, phase - 1.0, phase)
        in_transit = np.abs(phase_centered) < (duration / (2 * period))
        flux[in_transit] -= depth
        
    elif lc_type == 'Variable Star':
        # Continuous stellar pulsations (e.g. RR Lyrae or Cepheid)
        pulsation_amp = rng.uniform(0.015, 0.04) # large amplitude
        pulsation_freq = rng.uniform(1.0, 3.0)
        
        # Asymmetric saw-tooth-like pulsation profile
        sawtooth = (pulsation_freq * time) % 1.0
        flux += pulsation_amp * (sawtooth - 0.5)
        
    elif lc_type == 'Noise':
        # pure noise, no signals, but maybe an outlier/flare
        if rng.random() > 0.7:
            # Add a sudden stellar flare
            flare_idx = rng.integers(100, 900)
            flux[flare_idx:flare_idx+10] += rng.uniform(0.01, 0.03)
            
    # 3. Add Gaussian white noise
    noise_level = rng.uniform(0.0002, 0.0015)
    flux += rng.normal(0, noise_level, num_points)
    
    # Ensure flux is positive
    flux = np.maximum(flux, 0.01)
    
    return pd.DataFrame({'time': time, 'flux': flux})

def download_or_generate_dataset(dataset_path: str, samples_per_class: int = 25) -> None:
    """
    Downloads real Kepler/TESS data from MAST, falling back to high-fidelity
    simulated light curves to build a complete training set.
    """
    os.makedirs(dataset_path, exist_ok=True)
    
    classes = ['Planet Transit', 'Binary Eclipse', 'Blend', 'Variable Star', 'Noise']
    metadata = []
    
    logger.info(f"Preparing dataset at: {dataset_path}")
    
    # Try downloading a real lightcurve using Lightkurve/Astroquery first to showcase capability
    # but run asynchronously with fallback
    real_downloaded = False
    try:
        import lightkurve as lk
        logger.info("Astroquery/Lightkurve available. Attempting to download sample real Kepler light curve...")
        # Kepler-10 is a known exoplanet host
        search = lk.search_lightcurve('Kepler-10', quarter=1)
        if len(search) > 0:
            lc = search.download()
            if lc is not None:
                # Clean up and save as a real sample
                times = lc.time.value
                fluxes = lc.pdcsap_flux.value
                nan_mask = np.isnan(times) | np.isnan(fluxes)
                times = times[~nan_mask]
                fluxes = fluxes[~nan_mask]
                
                # Normalize
                fluxes = fluxes / np.nanmedian(fluxes)
                
                df_real = pd.DataFrame({'time': times, 'flux': fluxes})
                filename = "real_kepler10_transit.csv"
                df_real.to_csv(os.path.join(dataset_path, filename), index=False)
                metadata.append({
                    'filename': filename,
                    'label': 'Planet Transit',
                    'source': 'Kepler-10 Quarter 1'
                })
                real_downloaded = True
                logger.info("Successfully downloaded and saved Kepler-10 light curve.")
    except Exception as e:
        logger.warning(f"Could not download real Kepler-10 light curve: {e}. Moving to simulated fallback.")
        
    # Generate high-fidelity simulated datasets for the remaining samples
    for lc_class in classes:
        # Determine number of samples to generate (account for Kepler-10 if downloaded)
        n_samples = samples_per_class
        if lc_class == 'Planet Transit' and real_downloaded:
            n_samples -= 1
            
        for i in range(n_samples):
            seed = hash(lc_class) % 1000000 + i
            df = generate_synthetic_lightcurve(lc_class, num_points=1000, seed=seed)
            
            safe_name = lc_class.lower().replace(' ', '_')
            filename = f"{safe_name}_{i:03d}.csv"
            file_filepath = os.path.join(dataset_path, filename)
            df.to_csv(file_filepath, index=False)
            
            metadata.append({
                'filename': filename,
                'label': lc_class,
                'source': 'Simulation'
            })
            
    # Save metadata index CSV
    metadata_df = pd.DataFrame(metadata)
    metadata_df.to_csv(os.path.join(dataset_path, 'metadata.csv'), index=False)
    logger.info(f"Dataset preparation complete! Total samples: {len(metadata)} saved in {dataset_path}")

if __name__ == '__main__':
    download_or_generate_dataset(settings.DATASET_PATH, samples_per_class=25)
