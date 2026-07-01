from fastapi import APIRouter, HTTPException, status
from typing import List
import os
from app.core.config import settings
from app.models.schemas import HistoryItem
from app.services.history import HistoryService
from app.core.logging_config import logger

router = APIRouter()

@router.get("/", response_model=List[HistoryItem])
async def get_all_prediction_history():
    """
    Retrieves all exoplanet transit prediction records, ordered by date.
    """
    logger.info("Fetching history list")
    return HistoryService.get_all()

@router.get("/{file_id}", response_model=HistoryItem)
async def get_prediction_history_item(file_id: str):
    """
    Retrieves a single prediction run record by file ID.
    """
    logger.info(f"Fetching history item: {file_id}")
    item = HistoryService.get_by_id(file_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction history record not found."
        )
    return item

@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_prediction_history_item(file_id: str):
    """
    Deletes a prediction history record and removes the saved light curve file from the server.
    """
    logger.info(f"Deleting history item and corresponding files: {file_id}")
    
    # Check if item exists
    item = HistoryService.get_by_id(file_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found in database history."
        )
        
    # Delete database record
    success = HistoryService.delete(file_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete record from database."
        )
        
    # Attempt to delete file from upload directory
    try:
        deleted = False
        for filename in os.listdir(settings.UPLOAD_DIR):
            if filename.startswith(file_id):
                file_path = os.path.join(settings.UPLOAD_DIR, filename)
                if os.path.exists(file_path):
                    os.remove(file_path)
                    deleted = True
        if not deleted:
            logger.warning(f"Associated file for history item {file_id} was not found on disk.")
    except Exception as e:
        logger.error(f"Error deleting light curve file: {str(e)}")
        # Don't fail the request if file deletion fails, as database delete succeeded
        
    return

@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def clear_all_prediction_history():
    """
    Clears all history logs and deletes all uploaded light curve files.
    """
    logger.info("Clearing all exoplanet search logs and files")
    
    # 1. Clear database
    HistoryService.clear()
    
    # 2. Clear upload folder
    try:
        for filename in os.listdir(settings.UPLOAD_DIR):
            file_path = os.path.join(settings.UPLOAD_DIR, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
    except Exception as e:
        logger.error(f"Error cleaning upload directory: {str(e)}")
        
    return
