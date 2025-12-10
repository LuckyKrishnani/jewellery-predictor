"""
Feature Extractor
Extract deep features from jewelry images for analysis and visualization
"""

import torch
import numpy as np
from pathlib import Path
import yaml
import sys
from tqdm import tqdm
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import matplotlib.pyplot as plt
import seaborn as sns

sys.path.append(str(Path(__file__).parent.parent))

from src.models.weight_predictor import create_model
from src.dataset import JewelryWeightDataset
from src.transforms import get_val_transforms
from src.utils import load_checkpoint
from torch.utils.data import DataLoader


class FeatureExtractor:
    """Extract and analyze deep features from jewelry images"""
    
    def __init__(self, config_path: str = 'configs/default.yaml', checkpoint_path: str = None):
        # Load config
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Device
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Load model
        self.model = create_model(self.config['model']).to(self.device)
        
        # Load checkpoint
        if checkpoint_path is None:
            checkpoint_path = Path(self.config['training']['checkpoint_dir']) / self.config['training']['best_model_name']
        
        self.model, _, _, _ = load_checkpoint(
            self.model,
            Path(checkpoint_path),
            device=self.device
        )
        
        self.model.eval()
        
        print(f"Feature extractor initialized")
        print(f"Device: {self.device}")
    
    def extract_features(self, dataset_csv: str = 'data/dataset.csv') -> tuple:
        """
        Extract features from all images in dataset
        
        Returns:
            features, weights, metadata
        """
        # Load dataset
        dataset = JewelryWeightDataset(
            dataset_csv,
            transform=get_val_transforms(self.config['model']['input_size'])
        )
        
        dataloader = DataLoader(
            dataset,
            batch_size=self.config['training']['batch_size'],
            shuffle=False,
            num_workers=4
        )
        
        all_features = []
        all_weights = []
        all_metadata = []
        
        print("Extracting features...")
        
        with torch.no_grad():
            for images, weights, metadata in tqdm(dataloader):
                images = images.to(self.device)
                
                # Extract features
                features = self.model.extract_features(images)
                
                # Store
                all_features.append(features.cpu().numpy())
                all_weights.extend(weights.numpy())
                all_metadata.extend([
                    {
                        'id': metadata['id'][i].item(),
                        'title': metadata['title'][i],
                        'metal': metadata['metal'][i],
                        'source': metadata['source'][i]
                    }
                    for i in range(len(metadata['id']))
                ])
        
        # Concatenate features
        features = np.concatenate(all_features, axis=0)
        weights = np.array(all_weights)
        
        print(f"Extracted features shape: {features.shape}")
        
        return features, weights, all_metadata
    
    def visualize_features_pca(self, features, weights, metadata, save_path='results/features_pca.png'):
        """Visualize features using PCA"""
        print("Performing PCA...")
        
        # Apply PCA
        pca = PCA(n_components=2)
        features_2d = pca.fit_transform(features)
        
        # Plot
        plt.figure(figsize=(12, 8))
        
        scatter = plt.scatter(
            features_2d[:, 0],
            features_2d[:, 1],
            c=weights,
            cmap='viridis',
            s=50,
            alpha=0.6,
            edgecolors='k',
            linewidths=0.5
        )
        
        plt.colorbar(scatter, label='Weight (grams)')
        plt.xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}% variance)', fontsize=12, fontweight='bold')
        plt.ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}% variance)', fontsize=12, fontweight='bold')
        plt.title('Feature Space Visualization (PCA)', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return features_2d, pca
    
    def visualize_features_tsne(self, features, weights, metadata, save_path='results/features_tsne.png'):
        """Visualize features using t-SNE"""
        print("Performing t-SNE...")
        
        # Apply t-SNE
        tsne = TSNE(n_components=2, random_state=42, perplexity=30)
        features_2d = tsne.fit_transform(features)
        
        # Plot
        plt.figure(figsize=(12, 8))
        
        scatter = plt.scatter(
            features_2d[:, 0],
            features_2d[:, 1],
            c=weights,
            cmap='viridis',
            s=50,
            alpha=0.6,
            edgecolors='k',
            linewidths=0.5
        )
        
        plt.colorbar(scatter, label='Weight (grams)')
        plt.xlabel('t-SNE Component 1', fontsize=12, fontweight='bold')
        plt.ylabel('t-SNE Component 2', fontsize=12, fontweight='bold')
        plt.title('Feature Space Visualization (t-SNE)', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return features_2d
    
    def analyze_feature_importance(self, features, weights, save_path='results/feature_importance.png'):
        """Analyze feature importance via correlation"""
        print("Analyzing feature importance...")
        
        # Calculate correlation between each feature and weight
        correlations = []
        for i in range(features.shape[1]):
            corr = np.corrcoef(features[:, i], weights)[0, 1]
            correlations.append(abs(corr))
        
        correlations = np.array(correlations)
        
        # Get top features
        top_indices = np.argsort(correlations)[-20:][::-1]
        top_correlations = correlations[top_indices]
        
        # Plot
        plt.figure(figsize=(10, 8))
        plt.barh(range(len(top_indices)), top_correlations)
        plt.yticks(range(len(top_indices)), [f'Feature {i}' for i in top_indices])
        plt.xlabel('Absolute Correlation with Weight', fontsize=12, fontweight='bold')
        plt.title('Top 20 Most Important Features', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return correlations
    
    def cluster_by_weight_range(self, features, weights, metadata, save_path='results/weight_range_clusters.png'):
        """Cluster samples by weight range"""
        print("Clustering by weight range...")
        
        # Define weight ranges
        ranges = self.config['affordability']['weight_ranges']
        
        # Assign range labels
        range_labels = []
        for weight in weights:
            label = 'Unknown'
            for range_info in ranges:
                if range_info['min'] <= weight < range_info['max']:
                    label = range_info['name']
                    break
            range_labels.append(label)
        
        # Apply PCA for visualization
        pca = PCA(n_components=2)
        features_2d = pca.fit_transform(features)
        
        # Plot
        plt.figure(figsize=(14, 8))
        
        unique_labels = sorted(set(range_labels))
        colors = plt.cm.tab10(np.linspace(0, 1, len(unique_labels)))
        
        for label, color in zip(unique_labels, colors):
            mask = np.array(range_labels) == label
            plt.scatter(
                features_2d[mask, 0],
                features_2d[mask, 1],
                label=label,
                color=color,
                s=50,
                alpha=0.6,
                edgecolors='k',
                linewidths=0.5
            )
        
        plt.xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}% variance)', fontsize=12, fontweight='bold')
        plt.ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}% variance)', fontsize=12, fontweight='bold')
        plt.title('Jewelry Clustering by Weight Range', fontsize=14, fontweight='bold')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
    
    def run_analysis(self, dataset_csv: str = 'data/dataset.csv'):
        """Run complete feature analysis"""
        print("\n" + "="*80)
        print("FEATURE EXTRACTION AND ANALYSIS")
        print("="*80)
        
        # Extract features
        features, weights, metadata = self.extract_features(dataset_csv)
        
        # Save features
        np.save('results/features.npy', features)
        np.save('results/weights.npy', weights)
        print("\nSaved features to results/features.npy")
        
        # Visualizations
        print("\nGenerating visualizations...")
        self.visualize_features_pca(features, weights, metadata)
        self.visualize_features_tsne(features, weights, metadata)
        self.analyze_feature_importance(features, weights)
        self.cluster_by_weight_range(features, weights, metadata)
        
        print("\n" + "="*80)
        print("ANALYSIS COMPLETED")
        print("="*80)


def main():
    """Main function"""
    extractor = FeatureExtractor()
    extractor.run_analysis()


if __name__ == "__main__":
    main()
