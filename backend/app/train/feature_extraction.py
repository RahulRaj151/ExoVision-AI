import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis
from typing import Dict, Any, List, Tuple
from app.train.transit_detection import run_bls_search, detect_candidate_dips
import logging

logger = logging.getLogger(__name__)

def extract_features_from_arrays(time: np.ndarray, flux: np.ndarray) -> Dict[str, float]:
    """
    Extracts statistical, transit-fitting, and dip-finding features from a single light curve.
    
    Returns:
        Dict: Feature name mapping to float value.
    """
    # 1. Statistical features
    mean_val = float(np.mean(flux))
    median_val = float(np.median(flux))
    variance_val = float(np.var(flux))
    std_dev_val = float(np.std(flux))
    
    # Handle skewness and kurtosis safely
    if len(flux) > 2:
        skewness_val = float(skew(flux, nan_policy='omit'))
        kurtosis_val = float(kurtosis(flux, nan_policy='omit'))
    else:
        skewness_val = 0.0
        kurtosis_val = 0.0
        
    # Replace nan/inf with safe defaults
    skewness_val = 0.0 if np.isnan(skewness_val) or np.isinf(skewness_val) else skewness_val
    kurtosis_val = 0.0 if np.isnan(kurtosis_val) or np.isinf(kurtosis_val) else kurtosis_val
    
    # 2. Transit fitting features (BLS)
    bls_results = run_bls_search(time, flux)
    
    # 3. Peak/Dip detection features
    num_dips, max_prominence = detect_candidate_dips(flux)
    
    # Compile full feature set
    features = {
        'mean': mean_val,
        'median': median_val,
        'variance': variance_val,
        'std_dev': std_dev_val,
        'skewness': skewness_val,
        'kurtosis': kurtosis_val,
        'transit_depth': bls_results['depth'],
        'transit_duration': bls_results['duration'],
        'estimated_period': bls_results['period'],
        'snr': bls_results['snr'],
        'num_dips': float(num_dips),
        'peak_prominence': max_prominence
    }
    
    return features

def compile_features_dataframe(lightcurves: List[Tuple[np.ndarray, np.ndarray]], filenames: List[str] = None, labels: List[str] = None) -> pd.DataFrame:
    """
    Extracts features for a batch of light curves and returns a single Pandas DataFrame.
    """
    all_features = []
    
    for idx, (time, flux) in enumerate(lightcurves):
        try:
            lc_features = extract_features_from_arrays(time, flux)
            
            # Add metadata keys if provided
            if filenames is not None:
                lc_features['filename'] = filenames[idx]
            if labels is not None:
                lc_features['label'] = labels[idx]
                
            all_features.append(lc_features)
        except Exception as e:
            logger.error(f"Failed to extract features for light curve index {idx}: {str(e)}")
            
    df = pd.DataFrame(all_features)
    return df
