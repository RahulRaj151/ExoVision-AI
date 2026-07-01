from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class DataSummary(BaseModel):
    observations_count: int = Field(..., description="Number of data points in the light curve")
    duration_days: float = Field(..., description="Total span of observations in days")
    mean_flux: float = Field(..., description="Mean flux level")
    std_dev_flux: float = Field(..., description="Standard deviation of flux (noise measure)")
    columns_found: List[str] = Field(..., description="Columns identified in the uploaded data file")

class PredictionResult(BaseModel):
    label: str = Field(..., description="Classification label: 'CONFIRMED_PLANET', 'CANDIDATE', or 'FALSE_POSITIVE'")
    confidence: float = Field(..., description="Prediction confidence score between 0.0 and 1.0")
    orbital_period_days: float = Field(..., description="Estimated orbital period in days")
    transit_depth_ppm: float = Field(..., description="Estimated transit depth in parts-per-million (ppm)")
    transit_duration_hours: float = Field(..., description="Estimated transit duration in hours")
    transit_epoch_bjd: float = Field(..., description="Transit epoch (Barycentric Julian Date / BJD)")
    snr: float = Field(..., description="Signal-to-Noise Ratio of the transit signal")
    transit_fit_params: Optional[dict] = Field(None, description="Optional diagnostic fitting parameters")

class PlotPoint(BaseModel):
    time: float
    flux: float

class PlotSeries(BaseModel):
    x: List[float]
    y: List[float]

class PlotDataResponse(BaseModel):
    file_id: str
    raw: PlotSeries
    detrended: PlotSeries
    folded: PlotSeries
    model_fit: PlotSeries

class UploadResponse(BaseModel):
    file_id: str
    filename: str
    summary: DataSummary

class HistoryItem(BaseModel):
    id: str
    filename: str
    uploaded_at: datetime
    summary: DataSummary
    prediction: Optional[PredictionResult] = None

class PredictionRequest(BaseModel):
    file_id: str
    threshold: Optional[float] = Field(0.5, description="Decision threshold for planet confirmation classification")
