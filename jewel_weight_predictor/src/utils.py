"""
Utility Functions
Helper functions for training, evaluation, and model management
"""

import torch
import numpy as np
import random
from pathlib import Path
from typing import Optional


def set_seed(seed: int = 42):
    """Set random seed for reproducibility"""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    print(f"Random seed set to {seed}")


def save_checkpoint(
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    epoch: int,
    val_metric: float,
    save_path: Path,
    additional_info: Optional[dict] = None
):
    """Save model checkpoint"""
    checkpoint = {
        'epoch': epoch,
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'val_metric': val_metric,
    }
    
    if additional_info:
        checkpoint.update(additional_info)
    
    torch.save(checkpoint, save_path)


def load_checkpoint(
    model: torch.nn.Module,
    checkpoint_path: Path,
    optimizer: Optional[torch.optim.Optimizer] = None,
    device: str = 'cpu'
):
    """Load model checkpoint"""
    checkpoint = torch.load(checkpoint_path, map_location=device)
    
    model.load_state_dict(checkpoint['model_state_dict'])
    
    if optimizer is not None and 'optimizer_state_dict' in checkpoint:
        optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
    
    epoch = checkpoint.get('epoch', 0)
    val_metric = checkpoint.get('val_metric', None)
    
    print(f"Loaded checkpoint from epoch {epoch}")
    if val_metric is not None:
        print(f"Validation metric: {val_metric:.4f}")
    
    return model, optimizer, epoch, val_metric


class EarlyStopping:
    """Early stopping to prevent overfitting"""
    
    def __init__(self, patience: int = 10, mode: str = 'min', delta: float = 0.0):
        """
        Args:
            patience: Number of epochs to wait before stopping
            mode: 'min' or 'max' - whether to minimize or maximize metric
            delta: Minimum change to qualify as improvement
        """
        self.patience = patience
        self.mode = mode
        self.delta = delta
        self.counter = 0
        self.best_score = None
        self.early_stop = False
    
    def __call__(self, metric: float):
        """Check if should stop"""
        if self.best_score is None:
            self.best_score = metric
            return
        
        if self.mode == 'min':
            improved = metric < (self.best_score - self.delta)
        else:
            improved = metric > (self.best_score + self.delta)
        
        if improved:
            self.best_score = metric
            self.counter = 0
        else:
            self.counter += 1
            if self.counter >= self.patience:
                self.early_stop = True
    
    def should_stop(self) -> bool:
        """Check if should stop training"""
        return self.early_stop


class AverageMeter:
    """Computes and stores the average and current value"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.val = 0
        self.avg = 0
        self.sum = 0
        self.count = 0
    
    def update(self, val: float, n: int = 1):
        self.val = val
        self.sum += val * n
        self.count += n
        self.avg = self.sum / self.count


def calculate_rmse(predictions: np.ndarray, targets: np.ndarray) -> float:
    """Calculate Root Mean Squared Error"""
    mse = np.mean((predictions - targets) ** 2)
    rmse = np.sqrt(mse)
    return rmse


def calculate_mae(predictions: np.ndarray, targets: np.ndarray) -> float:
    """Calculate Mean Absolute Error"""
    mae = np.mean(np.abs(predictions - targets))
    return mae


def calculate_mape(predictions: np.ndarray, targets: np.ndarray) -> float:
    """Calculate Mean Absolute Percentage Error"""
    # Avoid division by zero
    mask = targets != 0
    mape = np.mean(np.abs((targets[mask] - predictions[mask]) / targets[mask])) * 100
    return mape


def calculate_r2_score(predictions: np.ndarray, targets: np.ndarray) -> float:
    """Calculate R² (coefficient of determination)"""
    ss_res = np.sum((targets - predictions) ** 2)
    ss_tot = np.sum((targets - np.mean(targets)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    return r2


def get_device():
    """Get available device"""
    if torch.cuda.is_available():
        device = torch.device('cuda')
        print(f"Using GPU: {torch.cuda.get_device_name(0)}")
    else:
        device = torch.device('cpu')
        print("Using CPU")
    return device


def count_parameters(model: torch.nn.Module) -> dict:
    """Count model parameters"""
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    
    return {
        'total': total,
        'trainable': trainable,
        'frozen': total - trainable
    }


if __name__ == "__main__":
    # Test utilities
    print("Testing utility functions...\n")
    
    # Test seed setting
    set_seed(42)
    
    # Test early stopping
    early_stopping = EarlyStopping(patience=3, mode='min')
    metrics = [0.5, 0.4, 0.45, 0.46, 0.47, 0.48]
    
    print("\nTesting Early Stopping:")
    for i, metric in enumerate(metrics):
        early_stopping(metric)
        print(f"Epoch {i+1}: metric={metric:.2f}, counter={early_stopping.counter}, stop={early_stopping.should_stop()}")
        if early_stopping.should_stop():
            break
    
    # Test metrics
    predictions = np.array([2.5, 3.0, 4.5, 5.0])
    targets = np.array([2.3, 3.2, 4.3, 5.2])
    
    print("\nTesting Metrics:")
    print(f"RMSE: {calculate_rmse(predictions, targets):.4f}")
    print(f"MAE: {calculate_mae(predictions, targets):.4f}")
    print(f"MAPE: {calculate_mape(predictions, targets):.4f}%")
    print(f"R²: {calculate_r2_score(predictions, targets):.4f}")
    
    print("\nAll utilities working correctly!")
