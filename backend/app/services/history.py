import json
import os
from typing import List, Optional
from datetime import datetime
from app.core.config import settings
from app.models.schemas import HistoryItem
from app.core.logging_config import logger

class HistoryService:
    @staticmethod
    def _read_db() -> List[dict]:
        file_path = settings.HISTORY_FILE
        if not os.path.exists(file_path):
            return []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    return []
                return json.loads(content)
        except Exception as e:
            logger.error(f"Failed to read history DB: {str(e)}")
            return []

    @staticmethod
    def _write_db(data: List[dict]) -> bool:
        file_path = settings.HISTORY_FILE
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, default=str, indent=2)
            return True
        except Exception as e:
            logger.error(f"Failed to write history DB: {str(e)}")
            return False

    @classmethod
    def get_all(cls) -> List[HistoryItem]:
        raw_items = cls._read_db()
        items = []
        for item in raw_items:
            try:
                # Convert ISO string back to datetime object
                if isinstance(item.get('uploaded_at'), str):
                    item['uploaded_at'] = datetime.fromisoformat(item['uploaded_at'].replace('Z', '+00:00'))
                items.append(HistoryItem(**item))
            except Exception as e:
                logger.error(f"Failed to parse history item: {str(e)}")
        # Sort history: newest first
        return sorted(items, key=lambda x: x.uploaded_at, reverse=True)

    @classmethod
    def get_by_id(cls, item_id: str) -> Optional[HistoryItem]:
        items = cls.get_all()
        for item in items:
            if item.id == item_id:
                return item
        return None

    @classmethod
    def save(cls, item: HistoryItem) -> bool:
        items = cls._read_db()
        
        # Check if already exists, overwrite if yes
        existing_idx = -1
        for idx, existing in enumerate(items):
            if existing.get('id') == item.id:
                existing_idx = idx
                break
                
        # Serialize item to dict
        # Use pydantic model_dump in pydantic v2
        item_dict = item.model_dump()
        item_dict['uploaded_at'] = item.uploaded_at.isoformat()
        if item.prediction:
            item_dict['prediction'] = item.prediction.model_dump()
            
        if existing_idx != -1:
            items[existing_idx] = item_dict
        else:
            items.append(item_dict)
            
        return cls._write_db(items)

    @classmethod
    def delete(cls, item_id: str) -> bool:
        items = cls._read_db()
        filtered_items = [item for item in items if item.get('id') != item_id]
        if len(filtered_items) == len(items):
            return False
        return cls._write_db(filtered_items)

    @classmethod
    def clear(cls) -> bool:
        return cls._write_db([])
