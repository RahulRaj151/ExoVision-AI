from fastapi import APIRouter, HTTPException, status
import os
from app.core.config import settings
from app.models.schemas import PredictionRequest, PredictionResult
from app.services.data_processing import DataProcessingService
from app.services.inference import InferenceService
from app.services.history import HistoryService
from app.core.logging_config import logger

router = APIRouter()

def _find_uploaded_file(file_id: str) -> str:
    """Helper to locate file in upload directory matching file_id."""
    for filename in os.listdir(settings.UPLOAD_DIR):
        if filename.startswith(file_id):
            return os.path.join(settings.UPLOAD_DIR, filename)
    raise FileNotFoundError(f"No file found with ID: {file_id}")

@router.post("/", response_model=PredictionResult)
async def run_transit_prediction(request: PredictionRequest):
    """
    Triggers the exoplanet neural network inference model on the uploaded light curve.
    Updates the prediction results in the history database.
    """
    logger.info(f"Received prediction request for file ID: {request.file_id}")
    
    # 1. Verify history item exists
    history_item = HistoryService.get_by_id(request.file_id)
    if not history_item:
        raise HTTPException(
            status_code=status.HTTP_444_NOT_FOUND if hasattr(status, 'HTTP_444_NOT_FOUND') else status.HTTP_404_NOT_FOUND,
            detail="The specified file ID does not exist in history records."
        )
        
    try:
        # 2. Locate and load raw file
        file_path = _find_uploaded_file(request.file_id)
        with open(file_path, "rb") as f:
            content = f.read()
            
        # 3. Parse content
        df = DataProcessingService.parse_file(content, os.path.basename(file_path))
        
        # 4. Execute ML model inference
        prediction = InferenceService.run_prediction(df, threshold=request.threshold)
        
        # 5. Save prediction in database
        history_item.prediction = prediction
        HistoryService.save(history_item)
        
        return prediction
        
    except FileNotFoundError as fnf_err:
        logger.warning(str(fnf_err))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(fnf_err)
        )
    except ValueError as val_err:
        logger.warning(f"Error parsing data: {str(val_err)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid light curve format during analysis: {str(val_err)}"
        )
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference pipeline error: {str(e)}"
        )
