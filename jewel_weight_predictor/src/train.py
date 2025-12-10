"""
Training Script for Jewelry Weight Predictor
Implements complete training loop with validation and checkpointing
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import pandas as pd
import numpy as np
from pathlib import Path
import yaml
import time
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple
import sys

sys.path.append(str(Path(__file__).parent.parent))

from src.models.weight_predictor import create_model
from src.dataset import JewelryWeightDataset, create_data_splits
from src.transforms import get_train_transforms, get_val_transforms
from src.utils import set_seed, save_checkpoint, load_checkpoint, EarlyStopping


class Trainer:
    """Training manager for jewelry weight prediction"""
    
    def __init__(self, config: dict):
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        print(f"Using device: {self.device}")
        if torch.cuda.is_available():
            print(f"GPU: {torch.cuda.get_device_name(0)}")
        
        # Set random seed
        set_seed(config['data']['random_seed'])
        
        # Create data splits
        self._prepare_data()
        
        # Create model
        self.model = create_model(config['model']).to(self.device)
        
        # Loss function (MSE for regression)
        self.criterion = nn.MSELoss()
        
        # Optimizer
        self.optimizer = self._create_optimizer()
        
        # Learning rate scheduler
        self.scheduler = self._create_scheduler()
        
        # Early stopping
        self.early_stopping = EarlyStopping(
            patience=config['training']['early_stopping_patience'],
            mode='min'
        )
        
        # Tracking
        self.history = {
            'train_loss': [],
            'train_rmse': [],
            'val_loss': [],
            'val_rmse': [],
            'learning_rate': []
        }
        
        # Checkpoint directory
        self.checkpoint_dir = Path(config['training']['checkpoint_dir'])
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        # Try to resume from checkpoint
        self.start_epoch = 1
        self.best_val_rmse = float('inf')
        self._load_checkpoint_if_exists()

    def _load_checkpoint_if_exists(self):
        """Load checkpoint if it exists to resume training"""
        latest_checkpoint_path = self.checkpoint_dir / 'latest_checkpoint.pth'

        if latest_checkpoint_path.exists():
            print(f"Loading checkpoint from {latest_checkpoint_path}")
            self.model, self.optimizer, epoch, val_rmse = load_checkpoint(
                self.model,
                latest_checkpoint_path,
                self.optimizer,
                self.device
            )

            self.start_epoch = epoch + 1
            self.best_val_rmse = val_rmse

            # Load additional training state if available
            checkpoint = torch.load(latest_checkpoint_path, map_location=self.device)
            if 'history' in checkpoint:
                self.history = checkpoint['history']
            if 'early_stopping_counter' in checkpoint:
                self.early_stopping.counter = checkpoint['early_stopping_counter']

            print(f"Resuming from epoch {epoch} with best RMSE: {val_rmse:.4f}g")
        else:
            print("No checkpoint found, starting fresh training")

    def _prepare_data(self):
        """Prepare train, val, test datasets and dataloaders using predefined splits"""
        config = self.config

        # Use predefined splits from data/checkpoints/
        train_csv = 'data/checkpoints/train.csv'
        val_csv = 'data/checkpoints/val.csv'
        test_csv = 'data/checkpoints/test.csv'

        # Create datasets
        self.train_dataset = JewelryWeightDataset(
            train_csv,
            transform=get_train_transforms(config['model']['input_size']),
            augment=True
        )

        self.val_dataset = JewelryWeightDataset(
            val_csv,
            transform=get_val_transforms(config['model']['input_size'])
        )

        self.test_dataset = JewelryWeightDataset(
            test_csv,
            transform=get_val_transforms(config['model']['input_size'])
        )
        
        # Check if CUDA is available for pin_memory
        pin_memory = torch.cuda.is_available()

        # Create dataloaders
        self.train_loader = DataLoader(
            self.train_dataset,
            batch_size=config['training']['batch_size'],
            shuffle=True,
            num_workers=0 if torch.cuda.is_available() else 2,  # Reduce workers for CPU
            pin_memory=pin_memory
        )

        self.val_loader = DataLoader(
            self.val_dataset,
            batch_size=config['training']['batch_size'],
            shuffle=False,
            num_workers=0 if torch.cuda.is_available() else 2,
            pin_memory=pin_memory
        )

        self.test_loader = DataLoader(
            self.test_dataset,
            batch_size=config['training']['batch_size'],
            shuffle=False,
            num_workers=0 if torch.cuda.is_available() else 2,
            pin_memory=pin_memory
        )
    
    def _create_optimizer(self):
        """Create optimizer"""
        config = self.config['training']
        
        if config['optimizer'].lower() == 'adamw':
            return optim.AdamW(
                self.model.parameters(),
                lr=config['learning_rate'],
                weight_decay=config['weight_decay']
            )
        elif config['optimizer'].lower() == 'adam':
            return optim.Adam(
                self.model.parameters(),
                lr=config['learning_rate'],
                weight_decay=config['weight_decay']
            )
        else:
            raise ValueError(f"Unknown optimizer: {config['optimizer']}")
    
    def _create_scheduler(self):
        """Create learning rate scheduler"""
        config = self.config['training']
        
        if config['scheduler'].lower() == 'cosine':
            return optim.lr_scheduler.CosineAnnealingLR(
                self.optimizer,
                T_max=config['epochs'],
                eta_min=1e-6
            )
        elif config['scheduler'].lower() == 'step':
            return optim.lr_scheduler.StepLR(
                self.optimizer,
                step_size=config['epochs'] // 3,
                gamma=0.1
            )
        else:
            return None
    
    def train_epoch(self) -> Tuple[float, float]:
        """Train for one epoch"""
        self.model.train()
        
        total_loss = 0.0
        total_rmse = 0.0
        num_batches = 0
        
        pbar = tqdm(self.train_loader, desc='Training')
        
        for images, weights, _ in pbar:
            images = images.to(self.device)
            weights = weights.to(self.device)
            
            # Forward pass
            self.optimizer.zero_grad()
            predictions = self.model(images)
            
            # Calculate loss
            loss = self.criterion(predictions, weights)
            
            # Backward pass
            loss.backward()
            self.optimizer.step()
            
            # Calculate RMSE
            rmse = torch.sqrt(loss)
            
            # Accumulate metrics
            total_loss += loss.item()
            total_rmse += rmse.item()
            num_batches += 1
            
            # Update progress bar
            pbar.set_postfix({
                'loss': loss.item(),
                'rmse': rmse.item()
            })
        
        avg_loss = total_loss / num_batches
        avg_rmse = total_rmse / num_batches
        
        return avg_loss, avg_rmse
    
    def validate(self) -> Tuple[float, float]:
        """Validate on validation set"""
        self.model.eval()
        
        total_loss = 0.0
        total_rmse = 0.0
        num_batches = 0
        
        with torch.no_grad():
            for images, weights, _ in tqdm(self.val_loader, desc='Validation'):
                images = images.to(self.device)
                weights = weights.to(self.device)
                
                # Forward pass
                predictions = self.model(images)
                
                # Calculate loss
                loss = self.criterion(predictions, weights)
                rmse = torch.sqrt(loss)
                
                # Accumulate metrics
                total_loss += loss.item()
                total_rmse += rmse.item()
                num_batches += 1
        
        avg_loss = total_loss / num_batches
        avg_rmse = total_rmse / num_batches
        
        return avg_loss, avg_rmse
    
    def train(self):
        """Complete training loop"""
        config = self.config['training']

        print("\n" + "="*60)
        if self.start_epoch > 1:
            print(f"Resuming Training from Epoch {self.start_epoch}")
        else:
            print("Starting Training")
        print("="*60)

        for epoch in range(self.start_epoch, config['epochs'] + 1):
            print(f"\nEpoch {epoch}/{config['epochs']}")
            print("-" * 60)
            
            # Train
            train_loss, train_rmse = self.train_epoch()
            
            # Validate
            val_loss, val_rmse = self.validate()
            
            # Get learning rate
            current_lr = self.optimizer.param_groups[0]['lr']
            
            # Update history
            self.history['train_loss'].append(train_loss)
            self.history['train_rmse'].append(train_rmse)
            self.history['val_loss'].append(val_loss)
            self.history['val_rmse'].append(val_rmse)
            self.history['learning_rate'].append(current_lr)
            
            # Print metrics
            print(f"\nTrain Loss: {train_loss:.4f} | Train RMSE: {train_rmse:.4f}g")
            print(f"Val Loss: {val_loss:.4f} | Val RMSE: {val_rmse:.4f}g")
            print(f"Learning Rate: {current_lr:.6f}")
            
            # Save best model
            if val_rmse < self.best_val_rmse:
                self.best_val_rmse = val_rmse
                save_path = self.checkpoint_dir / config['best_model_name']
                save_checkpoint(
                    self.model,
                    self.optimizer,
                    epoch,
                    val_rmse,
                    save_path
                )
                print(f"✓ Best model saved (RMSE: {val_rmse:.4f}g)")
            
            # Save latest checkpoint for resuming
            latest_checkpoint_path = self.checkpoint_dir / 'latest_checkpoint.pth'
            save_checkpoint(
                self.model,
                self.optimizer,
                epoch,
                val_rmse,
                latest_checkpoint_path,
                additional_info={
                    'history': self.history,
                    'early_stopping_counter': self.early_stopping.counter
                }
            )

            # Learning rate scheduling
            if self.scheduler is not None:
                self.scheduler.step()

            # Early stopping
            self.early_stopping(val_rmse)
            if self.early_stopping.should_stop():
                print(f"\nEarly stopping triggered at epoch {epoch}")
                break
        
        print("\n" + "="*60)
        print("Training Completed!")
        print(f"Best Validation RMSE: {self.best_val_rmse:.4f}g")
        print("="*60)
        
        # Save training history
        self._save_history()
        
        # Plot training curves
        self._plot_training_curves()
    
    def _save_history(self):
        """Save training history to CSV"""
        df = pd.DataFrame(self.history)
        df.to_csv('results/training_history.csv', index=False)
        print("\nTraining history saved to results/training_history.csv")
    
    def _plot_training_curves(self):
        """Plot and save training curves"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Loss curve
        axes[0].plot(self.history['train_loss'], label='Train Loss', linewidth=2)
        axes[0].plot(self.history['val_loss'], label='Val Loss', linewidth=2)
        axes[0].set_xlabel('Epoch', fontsize=12)
        axes[0].set_ylabel('Loss (MSE)', fontsize=12)
        axes[0].set_title('Training and Validation Loss', fontsize=14, fontweight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # RMSE curve
        axes[1].plot(self.history['train_rmse'], label='Train RMSE', linewidth=2)
        axes[1].plot(self.history['val_rmse'], label='Val RMSE', linewidth=2)
        axes[1].set_xlabel('Epoch', fontsize=12)
        axes[1].set_ylabel('RMSE (grams)', fontsize=12)
        axes[1].set_title('Training and Validation RMSE', fontsize=14, fontweight='bold')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('results/training_curves.png', dpi=300, bbox_inches='tight')
        print("Training curves saved to results/training_curves.png")
        plt.close()


def main():
    """Main training function"""
    # Load configuration
    with open('configs/default.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Create trainer
    trainer = Trainer(config)
    
    # Start training
    trainer.train()


if __name__ == "__main__":
    main()
