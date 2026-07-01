import os
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import Tuple, Dict, Any, List
import joblib
import logging
from app.core.config import settings
from app.train.preprocessing import preprocess_light_curve, resample_lightcurve
from app.train.feature_extraction import compile_features_dataframe
from app.train.models import RandomForestModelWrapper, CNNModelWrapper, LightCurve1DCNN

# Try importing Tensorboard
try:
    from torch.utils.tensorboard import SummaryWriter
    TENSORBOARD_AVAILABLE = True
except ImportError:
    TENSORBOARD_AVAILABLE = False

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def load_dataset(dataset_path: str) -> Tuple[List[np.ndarray], List[np.ndarray], List[str], List[str]]:
    """
    Loads all light curves listed in the metadata.csv index.
    
    Returns:
        Tuple: (times_list, fluxes_list, labels_list, filenames_list)
    """
    metadata_file = os.path.join(dataset_path, "metadata.csv")
    if not os.path.exists(metadata_file):
        raise FileNotFoundError(f"Metadata file not found at {metadata_file}. Run download_tess_data.py first.")
        
    df_meta = pd.read_csv(metadata_file)
    
    times_list = []
    fluxes_list = []
    labels = []
    filenames = []
    
    logger.info(f"Loading and preprocessing {len(df_meta)} light curves...")
    for idx, row in df_meta.iterrows():
        filepath = os.path.join(dataset_path, row['filename'])
        try:
            # Preprocess the lightcurve
            t, f, trend = preprocess_light_curve(filepath, row['filename'])
            times_list.append(t)
            fluxes_list.append(f)
            labels.append(row['label'])
            filenames.append(row['filename'])
        except Exception as e:
            logger.error(f"Failed to process {row['filename']}: {str(e)}")
            
    return times_list, fluxes_list, labels, filenames

def train_random_forest(
    X_train: np.ndarray, y_train: np.ndarray, 
    X_val: np.ndarray, y_val: np.ndarray, 
    scaler: StandardScaler, 
    label_encoder: LabelEncoder
) -> RandomForestModelWrapper:
    """Trains the Random Forest model and saves files."""
    # Scale features
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    
    # Initialize and fit model
    rf_wrapper = RandomForestModelWrapper()
    rf_wrapper.fit(X_train_scaled, y_train)
    
    # Save Random Forest
    rf_path = os.path.join(settings.MODEL_PATH, "random_forest.joblib")
    rf_wrapper.save(rf_path)
    
    # Verify validation accuracy
    preds = rf_wrapper.predict(X_val_scaled)
    acc = np.mean(preds == y_val)
    logger.info(f"Random Forest Validation Accuracy: {acc*100:.2f}%")
    
    return rf_wrapper

def train_cnn(
    X_train_seq: np.ndarray, y_train: np.ndarray,
    X_val_seq: np.ndarray, y_val: np.ndarray,
    label_encoder: LabelEncoder,
    device: str
) -> CNNModelWrapper:
    """Trains the 1D CNN model and saves checkpoints."""
    # Settings
    batch_size = settings.BATCH_SIZE
    epochs = settings.EPOCHS
    lr = settings.LEARNING_RATE
    
    # Convert arrays to PyTorch Tensors
    # Shape expected by Conv1d: (Batch, Channels=1, Length=1000)
    X_train_t = torch.tensor(X_train_seq[:, np.newaxis, :], dtype=torch.float32)
    y_train_t = torch.tensor(y_train, dtype=torch.long)
    X_val_t = torch.tensor(X_val_seq[:, np.newaxis, :], dtype=torch.float32)
    y_val_t = torch.tensor(y_val, dtype=torch.long)
    
    # Create DataLoaders
    train_dataset = TensorDataset(X_train_t, y_train_t)
    val_dataset = TensorDataset(X_val_t, y_val_t)
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    
    # Calculate Class Balancing Weights
    class_counts = np.bincount(y_train, minlength=len(label_encoder.classes_))
    # Avoid division by zero
    class_counts = np.maximum(class_counts, 1)
    weights = 1.0 / class_counts
    weights = weights / np.sum(weights) * len(label_encoder.classes_)
    weights_tensor = torch.tensor(weights, dtype=torch.float32).to(device)
    
    # Initialize Model Wrapper
    cnn_wrapper = CNNModelWrapper(input_length=X_train_seq.shape[1], num_classes=len(label_encoder.classes_), device=device)
    model = cnn_wrapper.model
    
    # Optimizer, Loss, Scheduler
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    criterion = nn.CrossEntropyLoss(weight=weights_tensor)
    scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.5)
    
    # Tensorboard logger
    tb_writer = None
    if TENSORBOARD_AVAILABLE:
        tb_log_dir = os.path.join(settings.REPORTS_DIR, "tensorboard")
        os.makedirs(tb_log_dir, exist_ok=True)
        tb_writer = SummaryWriter(log_dir=tb_log_dir)
        logger.info(f"TensorBoard logging initialized at {tb_log_dir}")
        
    best_val_loss = float('inf')
    patience = 8
    patience_counter = 0
    best_model_path = os.path.join(settings.MODEL_PATH, "model.pth")
    
    logger.info(f"Training CNN on {device}...")
    for epoch in range(1, epochs + 1):
        model.train()
        train_loss = 0.0
        correct = 0
        total = 0
        
        for batch_x, batch_y in train_loader:
            batch_x, batch_y = batch_x.to(device), batch_y.to(device)
            
            optimizer.zero_grad()
            outputs = model(batch_x)
            loss = criterion(outputs, batch_y)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item() * batch_x.size(0)
            _, predicted = torch.max(outputs, 1)
            total += batch_y.size(0)
            correct += (predicted == batch_y).sum().item()
            
        train_loss /= len(train_loader.dataset)
        train_acc = correct / total
        
        # Validation Loop
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        with torch.no_grad():
            for batch_x, batch_y in val_loader:
                batch_x, batch_y = batch_x.to(device), batch_y.to(device)
                outputs = model(batch_x)
                loss = criterion(outputs, batch_y)
                
                val_loss += loss.item() * batch_x.size(0)
                _, predicted = torch.max(outputs, 1)
                val_total += batch_y.size(0)
                val_correct += (predicted == batch_y).sum().item()
                
        val_loss /= len(val_loader.dataset)
        val_acc = val_correct / val_total
        
        scheduler.step()
        
        # Logging
        logger.info(f"Epoch {epoch}/{epochs} | Train Loss: {train_loss:.4f} Acc: {train_acc*100:.1f}% | Val Loss: {val_loss:.4f} Acc: {val_acc*100:.1f}%")
        
        if tb_writer:
            tb_writer.add_scalar("Loss/Train", train_loss, epoch)
            tb_writer.add_scalar("Loss/Val", val_loss, epoch)
            tb_writer.add_scalar("Accuracy/Train", train_acc, epoch)
            tb_writer.add_scalar("Accuracy/Val", val_acc, epoch)
            tb_writer.add_scalar("LR", scheduler.get_last_lr()[0], epoch)
            
        # Checkpoint & Early Stopping
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            cnn_wrapper.save(best_model_path)
            logger.info(f"--> Saved best model checkpoint to {best_model_path}")
            patience_counter = 0
        else:
            patience_counter += 1
            
        if patience_counter >= patience:
            logger.info(f"Early stopping triggered at epoch {epoch}.")
            break
            
    if tb_writer:
        tb_writer.close()
        
    # Load the best model weights back for evaluation
    cnn_wrapper.load(best_model_path)
    return cnn_wrapper

def run_pipeline() -> Tuple[Any, Any, StandardScaler, LabelEncoder]:
    """
    Runs the complete ML pipeline from loading data, extracting features,
    splitting dataset, scaling features, training models and saving artifacts.
    """
    # 1. Load data
    times_list, fluxes_list, labels, filenames = load_dataset(settings.DATASET_PATH)
    
    # 2. Fit Label Encoder
    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(labels)
    joblib.dump(label_encoder, os.path.join(settings.MODEL_PATH, "label_encoder.pkl"))
    logger.info(f"Saved label encoder for classes: {label_encoder.classes_}")
    
    # 3. Compile tabular features for Random Forest
    logger.info("Compiling features for Random Forest...")
    features_df = compile_features_dataframe(
        list(zip(times_list, fluxes_list)), 
        filenames=filenames, 
        labels=labels
    )
    # Remove metadata cols to get training arrays
    X_rf = features_df.drop(columns=['filename', 'label']).values
    
    # 4. Prepare resampled timeseries for CNN
    logger.info("Resampling light curves for CNN...")
    X_cnn_list = []
    for idx, (t, f) in enumerate(zip(times_list, fluxes_list)):
        new_t, new_f = resample_lightcurve(t, f, num_points=1000)
        X_cnn_list.append(new_f)
    X_cnn = np.array(X_cnn_list)
    
    # 5. Splits: Train/Val/Test (60/20/20)
    indices = np.arange(len(y))
    idx_train, idx_temp = train_test_split(indices, test_size=0.4, random_state=42, stratify=y)
    idx_val, idx_test = train_test_split(idx_temp, test_size=0.5, random_state=42, stratify=y[idx_temp])
    
    # 6. Fit and Save Scaler (using tabular features)
    scaler = StandardScaler()
    scaler.fit(X_rf[idx_train])
    joblib.dump(scaler, os.path.join(settings.MODEL_PATH, "scaler.pkl"))
    logger.info("Saved feature scaler.")
    
    # 7. Train Model 1: Random Forest
    logger.info("========== TRAINING MODEL 1: RANDOM FOREST ==========")
    rf_wrapper = train_random_forest(
        X_rf[idx_train], y[idx_train],
        X_rf[idx_val], y[idx_val],
        scaler, label_encoder
    )
    
    # 8. Train Model 2: 1D CNN
    logger.info("========== TRAINING MODEL 2: 1D CNN ==========")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if settings.DEVICE == "cpu":
        device = "cpu"
    elif settings.DEVICE == "cuda":
        device = "cuda" if torch.cuda.is_available() else "cpu"
        
    cnn_wrapper = train_cnn(
        X_cnn[idx_train], y[idx_train],
        X_cnn[idx_val], y[idx_val],
        label_encoder, device
    )
    
    # 9. Return sets for evaluation
    eval_data = {
        'rf': (X_rf[idx_test], y[idx_test]),
        'cnn': (X_cnn[idx_test], y[idx_test]),
        'metadata': [filenames[i] for i in idx_test]
    }
    
    # Save evaluation test sets for evaluation script
    joblib.dump(eval_data, os.path.join(settings.MODEL_PATH, "test_eval_data.joblib"))
    
    return rf_wrapper, cnn_wrapper, scaler, label_encoder

if __name__ == '__main__':
    run_pipeline()
