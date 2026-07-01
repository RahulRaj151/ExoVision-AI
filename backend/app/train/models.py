import torch
import torch.nn as nn
import numpy as np
from abc import ABC, abstractmethod
from sklearn.ensemble import RandomForestClassifier
from typing import Tuple, Dict, Any, Union
import joblib
import logging

logger = logging.getLogger(__name__)

# ========================================================
# ABSTRACT BASE MODEL INTERFACE
# ========================================================
class BaseExoplanetModel(ABC):
    """
    Abstract Base Class for all Exoplanet Detection models.
    Enables plug-and-play swapping of models (e.g. RF, CNN, Transformer)
    without modifying the API or inference services.
    """
    @abstractmethod
    def predict(self, input_data: Any) -> np.ndarray:
        """Predicts class labels for the inputs."""
        pass

    @abstractmethod
    def predict_proba(self, input_data: Any) -> np.ndarray:
        """Predicts class probabilities for the inputs."""
        pass

    @abstractmethod
    def save(self, filepath: str) -> None:
        """Saves the model state to disk."""
        pass

    @abstractmethod
    def load(self, filepath: str) -> None:
        """Loads the model state from disk."""
        pass

# ========================================================
# MODEL 1: RANDOM FOREST MODEL WRAPPER
# ========================================================
class RandomForestModelWrapper(BaseExoplanetModel):
    """
    Wraps Scikit-Learn's Random Forest Classifier.
    Trains on extracted tabular features of light curves.
    """
    def __init__(self, n_estimators: int = 150, max_depth: int = 12, random_state: int = 42):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            class_weight='balanced'
        )

    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        logger.info("Fitting Random Forest model...")
        self.model.fit(X, y)

    def predict(self, input_data: np.ndarray) -> np.ndarray:
        return self.model.predict(input_data)

    def predict_proba(self, input_data: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(input_data)

    def save(self, filepath: str) -> None:
        joblib.dump(self.model, filepath)
        logger.info(f"Random Forest model saved to {filepath}")

    def load(self, filepath: str) -> None:
        self.model = joblib.load(filepath)
        logger.info(f"Random Forest model loaded from {filepath}")

# ========================================================
# MODEL 2: PYTORCH 1D CNN
# ========================================================
class LightCurve1DCNN(nn.Module):
    """
    1D Convolutional Neural Network for raw/folded light curves.
    Architecture:
    Input -> Conv1D -> BatchNorm -> ReLU -> MaxPool -> Conv1D -> BatchNorm -> GlobalAveragePool -> Dense -> Softmax (via loss/inference)
    """
    def __init__(self, input_length: int = 1000, num_classes: int = 5):
        super().__init__()
        
        # Conv Block 1
        self.conv1 = nn.Conv1d(in_channels=1, out_channels=16, kernel_size=7, stride=1, padding=3)
        self.bn1 = nn.BatchNorm1d(16)
        self.relu1 = nn.ReLU()
        self.pool1 = nn.MaxPool1d(kernel_size=2) # Length becomes input_length // 2
        
        # Conv Block 2
        self.conv2 = nn.Conv1d(in_channels=16, out_channels=32, kernel_size=5, stride=1, padding=2)
        self.bn2 = nn.BatchNorm1d(32)
        self.relu2 = nn.ReLU()
        
        # Global Average Pool
        self.gap = nn.AdaptiveAvgPool1d(1) # Reduces length to 1
        
        # Fully Connected Classifier
        self.fc = nn.Linear(32, num_classes)
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Input shape: (Batch, Channels=1, Length)
        x = self.conv1(x)
        x = self.bn1(x)
        x = self.relu1(x)
        x = self.pool1(x)
        
        x = self.conv2(x)
        x = self.bn2(x)
        x = self.relu2(x)
        
        x = self.gap(x)          # Shape: (Batch, 32, 1)
        x = x.squeeze(-1)        # Shape: (Batch, 32)
        x = self.fc(x)           # Shape: (Batch, num_classes) (raw logits)
        return x

class CNNModelWrapper(BaseExoplanetModel):
    """
    Wraps PyTorch's LightCurve1DCNN to implement the BaseExoplanetModel interface.
    Trains on fixed-length, cleaned, and normalized light curve time-series.
    """
    def __init__(self, input_length: int = 1000, num_classes: int = 5, device: str = 'cpu'):
        self.input_length = input_length
        self.num_classes = num_classes
        self.device = torch.device(device)
        self.model = LightCurve1DCNN(input_length=input_length, num_classes=num_classes).to(self.device)

    def predict(self, input_data: np.ndarray) -> np.ndarray:
        self.model.eval()
        # Convert input data to torch tensor
        # Input shape expected: (Batch, Length) or (Batch, 1, Length)
        if len(input_data.shape) == 1:
            input_data = input_data[np.newaxis, :]
        if len(input_data.shape) == 2:
            input_data = input_data[:, np.newaxis, :]
            
        tensor_x = torch.tensor(input_data, dtype=torch.float32).to(self.device)
        with torch.no_grad():
            logits = self.model(tensor_x)
            preds = torch.argmax(logits, dim=1).cpu().numpy()
        return preds

    def predict_proba(self, input_data: np.ndarray) -> np.ndarray:
        self.model.eval()
        if len(input_data.shape) == 1:
            input_data = input_data[np.newaxis, :]
        if len(input_data.shape) == 2:
            input_data = input_data[:, np.newaxis, :]
            
        tensor_x = torch.tensor(input_data, dtype=torch.float32).to(self.device)
        with torch.no_grad():
            logits = self.model(tensor_x)
            probabilities = nn.functional.softmax(logits, dim=1).cpu().numpy()
        return probabilities

    def save(self, filepath: str) -> None:
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'input_length': self.input_length,
            'num_classes': self.num_classes
        }, filepath)
        logger.info(f"PyTorch CNN model saved to {filepath}")

    def load(self, filepath: str) -> None:
        checkpoint = torch.load(filepath, map_location=self.device)
        self.input_length = checkpoint.get('input_length', 1000)
        self.num_classes = checkpoint.get('num_classes', 5)
        self.model = LightCurve1DCNN(input_length=self.input_length, num_classes=self.num_classes).to(self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        logger.info(f"PyTorch CNN model loaded from {filepath}")
