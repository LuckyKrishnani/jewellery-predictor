"""
Model Evaluation Script
Comprehensive evaluation with metrics, visualizations, and error analysis
"""

import torch
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from tqdm import tqdm
import yaml
import sys
from sklearn.metrics import r2_score

sys.path.append(str(Path(__file__).parent.parent))

from src.models.weight_predictor import create_model
from src.dataset import JewelryWeightDataset
from src.transforms import get_val_transforms
from src.utils import load_checkpoint, calculate_rmse, calculate_mae, calculate_mape
from torch.utils.data import DataLoader


class ModelEvaluator:
    """Comprehensive model evaluation"""
    
    def __init__(self, config: dict, checkpoint_path: str):
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Load model
        self.model = create_model(config['model']).to(self.device)
        self.model, _, _, _ = load_checkpoint(
            self.model,
            Path(checkpoint_path),
            device=self.device
        )
        self.model.eval()
        
        # Load test dataset
        self.test_dataset = JewelryWeightDataset(
            'data/test.csv',
            transform=get_val_transforms(config['model']['input_size'])
        )
        
        self.test_loader = DataLoader(
            self.test_dataset,
            batch_size=config['training']['batch_size'],
            shuffle=False,
            num_workers=4
        )
    
    def predict(self):
        """Run predictions on test set"""
        all_predictions = []
        all_targets = []
        all_metadata = []
        
        print("Running predictions on test set...")
        
        with torch.no_grad():
            for images, weights, metadata in tqdm(self.test_loader):
                images = images.to(self.device)
                
                # Predict
                predictions = self.model(images)
                
                # Store results
                all_predictions.extend(predictions.cpu().numpy())
                all_targets.extend(weights.numpy())
                all_metadata.extend([
                    {
                        'id': metadata['id'][i].item(),
                        'title': metadata['title'][i],
                        'metal': metadata['metal'][i],
                        'source': metadata['source'][i]
                    }
                    for i in range(len(metadata['id']))
                ])
        
        return np.array(all_predictions), np.array(all_targets), all_metadata
    
    def calculate_metrics(self, predictions, targets):
        """Calculate comprehensive metrics"""
        metrics = {
            'RMSE': calculate_rmse(predictions, targets),
            'MAE': calculate_mae(predictions, targets),
            'MAPE': calculate_mape(predictions, targets),
            'R²': r2_score(targets, predictions),
            'Max Error': np.max(np.abs(predictions - targets)),
            'Min Error': np.min(np.abs(predictions - targets)),
            'Mean Error': np.mean(predictions - targets),
            'Std Error': np.std(predictions - targets)
        }
        
        return metrics
    
    def plot_predictions_vs_actual(self, predictions, targets, save_path='results/predictions_vs_actual.png'):
        """Plot predictions vs actual values"""
        plt.figure(figsize=(10, 8))
        
        # Scatter plot
        plt.scatter(targets, predictions, alpha=0.6, s=50, edgecolors='k', linewidths=0.5)
        
        # Perfect prediction line
        min_val = min(targets.min(), predictions.min())
        max_val = max(targets.max(), predictions.max())
        plt.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, label='Perfect Prediction')
        
        # Labels and title
        plt.xlabel('Actual Weight (grams)', fontsize=14, fontweight='bold')
        plt.ylabel('Predicted Weight (grams)', fontsize=14, fontweight='bold')
        plt.title('Predicted vs Actual Jewelry Weight', fontsize=16, fontweight='bold')
        plt.legend(fontsize=12)
        plt.grid(True, alpha=0.3)
        
        # Add R² score
        r2 = r2_score(targets, predictions)
        plt.text(0.05, 0.95, f'R² = {r2:.4f}', transform=plt.gca().transAxes,
                fontsize=12, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
    
    def plot_error_distribution(self, predictions, targets, save_path='results/error_distribution.png'):
        """Plot error distribution"""
        errors = predictions - targets
        
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Histogram
        axes[0].hist(errors, bins=30, edgecolor='black', alpha=0.7)
        axes[0].axvline(0, color='r', linestyle='--', linewidth=2, label='Zero Error')
        axes[0].set_xlabel('Prediction Error (grams)', fontsize=12, fontweight='bold')
        axes[0].set_ylabel('Frequency', fontsize=12, fontweight='bold')
        axes[0].set_title('Error Distribution', fontsize=14, fontweight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Box plot
        axes[1].boxplot(errors, vert=True)
        axes[1].set_ylabel('Prediction Error (grams)', fontsize=12, fontweight='bold')
        axes[1].set_title('Error Box Plot', fontsize=14, fontweight='bold')
        axes[1].grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
    
    def plot_error_by_weight_range(self, predictions, targets, save_path='results/error_by_weight_range.png'):
        """Analyze error by weight range"""
        errors = np.abs(predictions - targets)
        
        # Define weight ranges
        ranges = [
            (0, 2.5, 'Light (0-2.5g)'),
            (2.35, 5.0, 'Medium-Light (2.35-5g)'),
            (5.0, 9.65, 'Medium (5-9.65g)'),
            (9.65, 20.0, 'Heavy (9.65-20g)'),
            (20.0, 100.0, 'Very Heavy (20+g)')
        ]
        
        range_errors = []
        range_labels = []
        
        for min_w, max_w, label in ranges:
            mask = (targets >= min_w) & (targets < max_w)
            if mask.sum() > 0:
                range_errors.append(errors[mask])
                range_labels.append(f"{label}\n(n={mask.sum()})")
        
        # Box plot
        plt.figure(figsize=(12, 6))
        plt.boxplot(range_errors, labels=range_labels)
        plt.ylabel('Absolute Error (grams)', fontsize=12, fontweight='bold')
        plt.xlabel('Weight Range', fontsize=12, fontweight='bold')
        plt.title('Prediction Error by Weight Range', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3, axis='y')
        plt.xticks(rotation=15, ha='right')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
    
    def plot_correlation_matrix(self, predictions, targets, metadata, save_path='results/correlation_matrix.png'):
        """Plot correlation matrix with features"""
        # Create DataFrame
        df = pd.DataFrame({
            'Actual Weight': targets,
            'Predicted Weight': predictions,
            'Absolute Error': np.abs(predictions - targets),
            'Percentage Error': np.abs((predictions - targets) / targets) * 100
        })
        
        # Calculate correlation
        corr = df.corr()
        
        # Plot
        plt.figure(figsize=(10, 8))
        sns.heatmap(corr, annot=True, fmt='.3f', cmap='coolwarm', center=0,
                   square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('Feature Correlation Matrix', fontsize=16, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
    
    def analyze_worst_predictions(self, predictions, targets, metadata, top_n=10):
        """Analyze worst predictions"""
        errors = np.abs(predictions - targets)
        worst_indices = np.argsort(errors)[-top_n:][::-1]
        
        worst_predictions = []
        for idx in worst_indices:
            worst_predictions.append({
                'ID': metadata[idx]['id'],
                'Title': metadata[idx]['title'][:60],
                'Metal': metadata[idx]['metal'],
                'Source': metadata[idx]['source'],
                'Actual Weight (g)': f"{targets[idx]:.2f}",
                'Predicted Weight (g)': f"{predictions[idx]:.2f}",
                'Error (g)': f"{errors[idx]:.2f}",
                'Error (%)': f"{(errors[idx] / targets[idx] * 100):.1f}"
            })
        
        df = pd.DataFrame(worst_predictions)
        print("\n" + "="*80)
        print("WORST PREDICTIONS")
        print("="*80)
        print(df.to_string(index=False))
        print("="*80)
        
        return df
    
    def save_results(self, predictions, targets, metadata, metrics):
        """Save evaluation results"""
        # Save predictions
        results_df = pd.DataFrame({
            'id': [m['id'] for m in metadata],
            'title': [m['title'] for m in metadata],
            'metal': [m['metal'] for m in metadata],
            'source': [m['source'] for m in metadata],
            'actual_weight': targets,
            'predicted_weight': predictions,
            'absolute_error': np.abs(predictions - targets),
            'percentage_error': np.abs((predictions - targets) / targets) * 100
        })
        
        results_df.to_csv('results/test_predictions.csv', index=False)
        print("\nSaved: results/test_predictions.csv")
        
        # Save metrics
        metrics_df = pd.DataFrame([metrics])
        metrics_df.to_csv('results/test_metrics.csv', index=False)
        print("Saved: results/test_metrics.csv")
    
    def evaluate(self):
        """Run complete evaluation"""
        print("\n" + "="*80)
        print("MODEL EVALUATION")
        print("="*80)
        
        # Get predictions
        predictions, targets, metadata = self.predict()
        
        # Calculate metrics
        print("\nCalculating metrics...")
        metrics = self.calculate_metrics(predictions, targets)
        
        print("\n" + "-"*80)
        print("PERFORMANCE METRICS")
        print("-"*80)
        for metric, value in metrics.items():
            if metric == 'MAPE':
                print(f"{metric:20s}: {value:.2f}%")
            else:
                print(f"{metric:20s}: {value:.4f}")
        print("-"*80)
        
        # Generate visualizations
        print("\nGenerating visualizations...")
        self.plot_predictions_vs_actual(predictions, targets)
        self.plot_error_distribution(predictions, targets)
        self.plot_error_by_weight_range(predictions, targets)
        self.plot_correlation_matrix(predictions, targets, metadata)
        
        # Analyze worst predictions
        worst_df = self.analyze_worst_predictions(predictions, targets, metadata)
        worst_df.to_csv('results/worst_predictions.csv', index=False)
        
        # Save results
        self.save_results(predictions, targets, metadata, metrics)
        
        print("\n" + "="*80)
        print("EVALUATION COMPLETED")
        print("="*80)
        
        return metrics, predictions, targets


def main():
    """Main evaluation function"""
    # Load configuration
    with open('configs/default.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Checkpoint path
    checkpoint_path = Path(config['training']['checkpoint_dir']) / config['training']['best_model_name']
    
    if not checkpoint_path.exists():
        print(f"Error: Checkpoint not found at {checkpoint_path}")
        print("Please train the model first using train.py")
        return
    
    # Create evaluator
    evaluator = ModelEvaluator(config, str(checkpoint_path))
    
    # Run evaluation
    evaluator.evaluate()


if __name__ == "__main__":
    main()
