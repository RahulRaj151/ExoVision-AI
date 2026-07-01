from fastapi import APIRouter, HTTPException, status
import os
from typing import Tuple
import numpy as np
import pandas as pd
from app.core.config import settings
from app.models.schemas import PlotDataResponse, PlotSeries
from app.services.data_processing import DataProcessingService
from app.services.history import HistoryService
from app.core.logging_config import logger

router = APIRouter()

def _find_uploaded_file(file_id: str) -> str:
    """Helper to locate file in upload directory matching file_id."""
    for filename in os.listdir(settings.UPLOAD_DIR):
        if filename.startswith(file_id):
            return os.path.join(settings.UPLOAD_DIR, filename)
    raise FileNotFoundError(f"No file found with ID: {file_id}")

def _downsample_series(x: np.ndarray, y: np.ndarray, max_points: int = 1500) -> Tuple[np.ndarray, np.ndarray]:
    """
    Downsamples the dataset to speed up transmission and rendering in Plotly,
    using simple uniform sampling.
    """
    if len(x) <= max_points:
        return x, y
    indices = np.linspace(0, len(x) - 1, max_points, dtype=int)
    return x[indices], y[indices]

@router.get("/{file_id}", response_model=PlotDataResponse)
async def get_plot_data(file_id: str):
    """
    Retrieves light curve plot coordinates including raw flux,
    detrended flux, phase-folded flux, and the transit model fit.
    """
    logger.info(f"Generating plot data for file ID: {file_id}")
    
    # 1. Fetch from history to see if we have predictions
    history_item = HistoryService.get_by_id(file_id)
    if not history_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File records not found in database history."
        )
        
    try:
        # 2. Load file data
        file_path = _find_uploaded_file(file_id)
        with open(file_path, "rb") as f:
            content = f.read()
            
        df = DataProcessingService.parse_file(content, os.path.basename(file_path))
        
        times = df['time'].values
        fluxes = df['flux'].values
        
        # 3. Calculate Detrended flux
        detrended_flux, trend_flux = DataProcessingService.detrend_light_curve(df)
        
        # 4. Phase fold if prediction parameters exist
        pred = history_item.prediction
        if pred:
            period = pred.orbital_period_days
            epoch = pred.transit_epoch_bjd
            depth_ppm = pred.transit_depth_ppm
            duration_hours = pred.transit_duration_hours
        else:
            # Fallback values if prediction hasn't been run yet
            period = 3.524
            epoch = float(times.min())
            depth_ppm = 1000.0
            duration_hours = 3.0
            
        folded_phase, folded_flux = DataProcessingService.phase_fold(times, detrended_flux, period, epoch)
        
        # 5. Generate transit model fit based on prediction parameters
        model_fit_flux = DataProcessingService.generate_transit_model(folded_phase, period, depth_ppm, duration_hours)
        
        # Downsample large series to optimize payload size
        raw_x, raw_y = _downsample_series(times, fluxes, max_points=2000)
        det_x, det_y = _downsample_series(times, detrended_flux, max_points=2000)
        
        # Folded data downsampling (downsample less to preserve transit shape resolution)
        fold_x, fold_y = _downsample_series(folded_phase, folded_flux, max_points=3000)
        # Match model fit points with folded phases
        model_x, model_y = _downsample_series(folded_phase, model_fit_flux, max_points=3000)
        
        return PlotDataResponse(
            file_id=file_id,
            raw=PlotSeries(x=raw_x.tolist(), y=raw_y.tolist()),
            detrended=PlotSeries(x=det_x.tolist(), y=det_y.tolist()),
            folded=PlotSeries(x=fold_x.tolist(), y=fold_y.tolist()),
            model_fit=PlotSeries(x=model_x.tolist(), y=model_y.tolist())
        )
        
    except FileNotFoundError as fnf_err:
        logger.warning(str(fnf_err))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(fnf_err)
        )
    except Exception as e:
        logger.error(f"Failed to generate plot series: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error compiling light curve visualization series: {str(e)}"
        )
