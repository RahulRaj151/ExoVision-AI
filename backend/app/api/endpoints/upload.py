from fastapi import APIRouter, UploadFile, File, HTTPException, status
import uuid
import os
from datetime import datetime
from app.core.config import settings
from app.models.schemas import UploadResponse, DataSummary, HistoryItem
from app.services.data_processing import DataProcessingService
from app.services.history import HistoryService
from app.core.logging_config import logger

router = APIRouter()

@router.post("/", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_light_curve_file(file: UploadFile = File(...)):
    """
    Upload an astronomical light curve data file (CSV, JSON, or TXT).
    Processes headers, validates structure, returns basic statistical summary.
    """
    logger.info(f"Received file upload request: {file.filename}")
    
    # 1. Validate file extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ['.csv', '.txt', '.json', '.fits', '.fit']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Please upload a .csv, .txt, .json, or .fits file."
        )
        
    try:
        # Read file content
        content = await file.read()
        
        # 2. Parse and validate using DataProcessingService
        df = DataProcessingService.parse_file(content, file.filename)
        
        # Generate file ID and paths
        file_id = str(uuid.uuid4())
        saved_filename = f"{file_id}{ext}"
        save_path = os.path.join(settings.UPLOAD_DIR, saved_filename)
        
        # 3. Save raw file content to upload directory
        with open(save_path, "wb") as f:
            f.write(content)
            
        # Get column names for summary
        columns_found = ['time', 'flux']
        summary_dict = DataProcessingService.get_summary(df, columns_found)
        summary = DataSummary(**summary_dict)
        
        # 4. Initialize history item record
        history_item = HistoryItem(
            id=file_id,
            filename=file.filename,
            uploaded_at=datetime.utcnow(),
            summary=summary,
            prediction=None
        )
        HistoryService.save(history_item)
        
        logger.info(f"File uploaded successfully. Assigned ID: {file_id}")
        
        return UploadResponse(
            file_id=file_id,
            filename=file.filename,
            summary=summary
        )
        
    except ValueError as val_err:
        logger.warning(f"Validation error during file upload: {str(val_err)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(val_err)
        )
    except Exception as e:
        logger.error(f"Unexpected error during file upload: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error processing file upload: {str(e)}"
        )
