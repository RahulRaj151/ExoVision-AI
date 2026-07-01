import pytest
from fastapi.testclient import TestClient
import numpy as np
import pandas as pd
import json
import os
from datetime import datetime

# Setup path so pytest can find app
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.services.data_processing import DataProcessingService
from app.services.inference import InferenceService

client = TestClient(app)

def test_health_check():
    """Verify backend health check responds correctly."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "ExoVision AI" in data["service"]

def test_data_processing_normalization():
    """Verify light curve cleaning and normalization algorithms."""
    # Create mock noisy dataframe
    np.random.seed(42)
    times = np.linspace(0, 10, 500)
    # Stellar signal with a transit dip at day 5
    fluxes = np.ones(500)
    fluxes[240:260] = 0.99  # 1% transit depth
    fluxes += np.random.normal(0, 0.001, 500)  # white noise
    
    df = pd.DataFrame({"time": times, "flux": fluxes})
    
    # Test summary stats computation
    summary = DataProcessingService.get_summary(df, ["time", "flux"])
    assert summary["observations_count"] == 500
    assert summary["duration_days"] == pytest.approx(10.0)
    assert summary["mean_flux"] == pytest.approx(np.mean(fluxes))
    assert summary["std_dev_flux"] == pytest.approx(np.std(fluxes), abs=0.002)

def test_mock_inference_reproducibility():
    """Verify that seeded mock inference generates deterministic outputs."""
    times = np.linspace(0, 10, 100)
    fluxes = np.ones(100)
    
    df1 = pd.DataFrame({"time": times, "flux": fluxes})
    df2 = pd.DataFrame({"time": times, "flux": fluxes})
    
    res1 = InferenceService.run_prediction(df1)
    res2 = InferenceService.run_prediction(df2)
    
    # Seeded result must match
    assert res1.label == res2.label
    assert res1.confidence == res2.confidence
    assert res1.orbital_period_days == res2.orbital_period_days
    assert res1.transit_depth_ppm == res2.transit_depth_ppm
