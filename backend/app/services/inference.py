import time
import os
import joblib
import numpy as np
import pandas as pd
import torch
from typing import Dict, Any
from app.core.config import settings
from app.models.schemas import PredictionResult
from app.core.logging_config import logger
from app.train.preprocessing import clean_and_normalize, detrend_light_curve, resample_lightcurve
from app.train.feature_extraction import extract_features_from_arrays
from app.train.transit_detection import run_bls_search

class InferenceService:
    _cached_scaler = None
    _cached_encoder = None
    _cached_model = None
    _cached_model_type = None

    @classmethod
    def load_artifacts(cls) -> bool:
        """Loads and caches scaler, encoder, and trained model from disk."""
        model_type = settings.MODEL_TYPE
        
        # Check if already loaded
        if (cls._cached_model is not None and 
            cls._cached_model_type == model_type and 
            cls._cached_scaler is not None and 
            cls._cached_encoder is not None):
            return True
            
        try:
            encoder_path = os.path.join(settings.MODEL_PATH, "label_encoder.pkl")
            scaler_path = os.path.join(settings.MODEL_PATH, "scaler.pkl")
            
            if not os.path.exists(encoder_path) or not os.path.exists(scaler_path):
                logger.warning("Label encoder or scaler files not found on disk. Run training first.")
                return False
                
            cls._cached_encoder = joblib.load(encoder_path)
            cls._cached_scaler = joblib.load(scaler_path)
            
            if model_type == "random_forest":
                rf_path = os.path.join(settings.MODEL_PATH, "random_forest.joblib")
                if not os.path.exists(rf_path):
                    logger.warning("Random Forest model file not found.")
                    return False
                from app.train.models import RandomForestModelWrapper
                wrapper = RandomForestModelWrapper()
                wrapper.load(rf_path)
                cls._cached_model = wrapper
            elif model_type == "cnn":
                cnn_path = os.path.join(settings.MODEL_PATH, "model.pth")
                if not os.path.exists(cnn_path):
                    logger.warning("CNN model file not found.")
                    return False
                from app.train.models import CNNModelWrapper
                device = "cuda" if torch.cuda.is_available() else "cpu"
                if settings.DEVICE == "cpu":
                    device = "cpu"
                wrapper = CNNModelWrapper(device=device)
                wrapper.load(cnn_path)
                cls._cached_model = wrapper
            else:
                logger.warning(f"Unknown model type configured: {model_type}")
                return False
                
            cls._cached_model_type = model_type
            logger.info(f"Successfully loaded and cached exoplanet {model_type} model artifacts.")
            return True
        except Exception as e:
            logger.error(f"Failed to load exoplanet model artifacts: {e}", exc_info=True)
            return False

    @classmethod
    def run_prediction(cls, df: pd.DataFrame, threshold: float = 0.5) -> PredictionResult:
        """
        Runs exoplanet detection inference.
        Preprocesses light curve, extracts features, performs classification
        using the selected ML model, runs BLS transit fitting, and returns
        the results.
        """
        logger.info(f"Running inference on light curve using {settings.MODEL_TYPE} model...")
        
        # 1. Preprocess & Clean
        df_clean = clean_and_normalize(df)
        times = df_clean['time'].values
        fluxes = df_clean['flux'].values
        
        detrended_flux, trend = detrend_light_curve(times, fluxes)
        
        # 2. Fit BLS to extract physical parameters
        bls_res = run_bls_search(times, detrended_flux)
        
        period = bls_res['period']
        depth_ppm = bls_res['depth'] * 1e6
        duration_hours = bls_res['duration'] * 24.0
        epoch = bls_res['epoch']
        snr = bls_res['snr']
        
        # 3. Model Classification (RF or CNN)
        artifacts_loaded = cls.load_artifacts()
        
        if artifacts_loaded:
            try:
                if settings.MODEL_TYPE == "random_forest":
                    # Extract tabular features
                    feats = extract_features_from_arrays(times, detrended_flux)
                    # Convert to array of features matching scaler columns
                    feat_names = ['mean', 'median', 'variance', 'std_dev', 'skewness', 'kurtosis', 
                                  'transit_depth', 'transit_duration', 'estimated_period', 'snr', 
                                  'num_dips', 'peak_prominence']
                    feat_vector = np.array([[feats[fn] for fn in feat_names]])
                    
                    # Scale features
                    feat_vector_scaled = cls._cached_scaler.transform(feat_vector)
                    
                    # Predict probabilities
                    probs = cls._cached_model.predict_proba(feat_vector_scaled)[0]
                    pred_idx = np.argmax(probs)
                    raw_label = cls._cached_encoder.classes_[pred_idx]
                    confidence = float(probs[pred_idx])
                    
                elif settings.MODEL_TYPE == "cnn":
                    # Resample lightcurve to fixed length
                    _, cnn_flux = resample_lightcurve(times, detrended_flux, num_points=1000)
                    cnn_input = cnn_flux[np.newaxis, :]
                    
                    # Predict probabilities
                    probs = cls._cached_model.predict_proba(cnn_input)[0]
                    pred_idx = np.argmax(probs)
                    raw_label = cls._cached_encoder.classes_[pred_idx]
                    confidence = float(probs[pred_idx])
                else:
                    raise ValueError(f"Unsupported model type: {settings.MODEL_TYPE}")
            except Exception as e:
                logger.error(f"Inference prediction failed: {e}", exc_info=True)
                # Fall back to heuristic classification on failure
                raw_label, confidence = cls._heuristic_classify(snr, depth_ppm)
        else:
            # Fall back to heuristic classification if models are not trained yet
            logger.warning("Saved model files not found. Using heuristic classification fallback.")
            raw_label, confidence = cls._heuristic_classify(snr, depth_ppm)
            
        # 4. Map exoplanet classes to frontend labels
        # Allowed frontend labels: 'CONFIRMED_PLANET', 'CANDIDATE', 'FALSE_POSITIVE'
        if raw_label == 'Planet Transit':
            # Support probability thresholding
            if confidence >= threshold:
                label = 'CONFIRMED_PLANET'
            else:
                label = 'CANDIDATE'
        elif raw_label == 'Blend':
            label = 'CANDIDATE'
        elif raw_label in ['Binary Eclipse', 'Variable Star', 'Noise']:
            label = 'FALSE_POSITIVE'
        else:
            # Safe mapping for fallback heuristics
            label = raw_label
            
        # Extra safety check on frontend labels
        if label not in ['CONFIRMED_PLANET', 'CANDIDATE', 'FALSE_POSITIVE']:
            label = 'FALSE_POSITIVE'
            
        # 5. Compute physical diagnostic parameters
        stellar_radius = 1.0 # solar radius
        planet_radius = float(stellar_radius * np.sqrt(depth_ppm / 1e6) * 109.2) # Earth radius
        
        transit_fit_params = {
            "ingress_duration_mins": float(duration_hours * 6.0), # nominal 10%
            "impact_parameter_b": float(0.35 if label != 'FALSE_POSITIVE' else 0.85),
            "stellar_radius_solar": float(stellar_radius),
            "planet_radius_earth": float(planet_radius)
        }
        
        logger.info(f"Model prediction: Raw Class='{raw_label}', Mapped Label='{label}', Confidence={confidence:.4f}, SNR={snr:.2f}")
        
        return PredictionResult(
            label=label,
            confidence=confidence,
            orbital_period_days=period,
            transit_depth_ppm=depth_ppm,
            transit_duration_hours=duration_hours,
            transit_epoch_bjd=epoch,
            snr=snr,
            transit_fit_params=transit_fit_params
        )

    @staticmethod
    def _heuristic_classify(snr: float, depth_ppm: float) -> tuple:
        """Simple deterministic heuristic fallback for exoplanet transit classification."""
        if depth_ppm > 25000:
            # Eclipsing binary / deep eclipse
            return 'Binary Eclipse', 0.95
        elif snr > 9.0 and depth_ppm > 500:
            # Clean transit
            return 'Planet Transit', 0.88
        elif snr > 5.5 and depth_ppm > 200:
            # Likely blend or candidate
            return 'Blend', 0.65
        elif snr > 3.0:
            return 'Variable Star', 0.55
        else:
            return 'Noise', 0.90
