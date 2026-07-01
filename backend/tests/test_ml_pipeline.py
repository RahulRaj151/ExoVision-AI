import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import numpy as np
import pandas as pd
import tempfile
import torch
from app.train.preprocessing import clean_and_normalize, remove_outliers, detrend_light_curve, resample_lightcurve
from app.train.feature_extraction import extract_features_from_arrays, compile_features_dataframe
from app.train.transit_detection import run_bls_search, detect_candidate_dips
from app.train.models import LightCurve1DCNN, RandomForestModelWrapper, CNNModelWrapper
from app.services.inference import InferenceService
from app.models.schemas import PredictionResult

def test_preprocessing():
    # Setup test curve: flat line with one outlier
    time = np.linspace(0, 10, 100)
    flux = np.ones(100)
    flux[50] = 5.0 # extreme outlier
    
    df = pd.DataFrame({'time': time, 'flux': flux})
    
    # Test clean and normalize
    df_clean = clean_and_normalize(df)
    assert df_clean['flux'].iloc[0] == pytest.approx(1.0)
    
    # Test outlier removal
    df_no_outliers = remove_outliers(df_clean)
    assert len(df_no_outliers) == 99
    assert df_no_outliers['flux'].max() < 2.0
    
    # Test detrending
    det_f, trend = detrend_light_curve(time, flux, window_size_days=2.0)
    assert len(det_f) == 100
    assert len(trend) == 100
    
    # Test resampling
    new_t, new_f = resample_lightcurve(time, flux, num_points=50)
    assert len(new_t) == 50
    assert len(new_f) == 50

def test_transit_detection():
    # Set up simulated transit signal (period = 3.0 days)
    np.random.seed(42)
    time = np.linspace(0, 9, 300)
    flux = np.ones(300)
    
    # Dip at phase 0 with period 3.0, depth 0.01 (10000 ppm)
    phase = (time / 3.0) % 1.0
    in_transit = (phase < 0.05) | (phase > 0.95)
    flux[in_transit] -= 0.01
    
    # Run BLS
    bls_res = run_bls_search(time, flux)
    assert bls_res['period'] == pytest.approx(3.0, abs=0.1)
    assert bls_res['depth'] == pytest.approx(0.01, abs=0.005)
    assert bls_res['snr'] > 5.0
    
    # Test dip detection
    num_dips, max_prom = detect_candidate_dips(flux)
    assert num_dips > 0
    assert max_prom == pytest.approx(0.01, abs=0.005)

def test_feature_extraction():
    time = np.linspace(0, 10, 100)
    flux = np.ones(100)
    
    feats = extract_features_from_arrays(time, flux)
    assert 'mean' in feats
    assert 'variance' in feats
    assert 'skewness' in feats
    assert 'transit_depth' in feats
    assert 'snr' in feats
    assert 'num_dips' in feats
    
    # Batch compile
    df_feats = compile_features_dataframe([(time, flux)], filenames=['test.csv'], labels=['Noise'])
    assert len(df_feats) == 1
    assert df_feats['filename'].iloc[0] == 'test.csv'
    assert df_feats['label'].iloc[0] == 'Noise'

def test_pytorch_cnn_forward_pass():
    # Input shape: (Batch=4, Channels=1, Length=1000)
    x = torch.randn(4, 1, 1000)
    model = LightCurve1DCNN(input_length=1000, num_classes=5)
    out = model(x)
    assert out.shape == (4, 5)

def test_model_wrappers_save_load():
    with tempfile.TemporaryDirectory() as tmpdir:
        # 1. Random Forest Wrapper
        rf_path = os.path.join(tmpdir, "rf.joblib")
        rf = RandomForestModelWrapper()
        
        # Train on mock data
        X = np.random.randn(10, 12)
        y = np.array([0, 1, 2, 3, 4, 0, 1, 2, 3, 4])
        rf.fit(X, y)
        
        rf.save(rf_path)
        assert os.path.exists(rf_path)
        
        rf2 = RandomForestModelWrapper()
        rf2.load(rf_path)
        assert len(rf2.predict(X)) == 10
        
        # 2. CNN Wrapper
        cnn_path = os.path.join(tmpdir, "cnn.pth")
        cnn = CNNModelWrapper(input_length=100, num_classes=5, device='cpu')
        cnn.save(cnn_path)
        assert os.path.exists(cnn_path)
        
        cnn2 = CNNModelWrapper(device='cpu')
        cnn2.load(cnn_path)
        assert cnn2.input_length == 100
        assert cnn2.num_classes == 5

def test_inference_service_fallback():
    # Verify that inference runs and falls back to heuristic if models don't exist
    times = np.linspace(0, 10, 200)
    fluxes = np.ones(200)
    df = pd.DataFrame({'time': times, 'flux': fluxes})
    
    res = InferenceService.run_prediction(df)
    assert isinstance(res, PredictionResult)
    assert res.label in ['CONFIRMED_PLANET', 'CANDIDATE', 'FALSE_POSITIVE']
    assert 0.0 <= res.confidence <= 1.0
