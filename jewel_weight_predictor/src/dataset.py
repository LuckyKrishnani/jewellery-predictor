"""
Jewelry Weight Dataset
PyTorch Dataset class for loading jewelry images and weights
"""

import torch
from torch.utils.data import Dataset
import pandas as pd
from PIL import Image
from pathlib import Path
from typing import Optional, Callable
import numpy as np


class JewelryWeightDataset(Dataset):
    """
    Dataset for jewelry weight prediction
    
    Args:
        csv_file: Path to dataset CSV file
        transform: Optional transform to be applied on images
        augment: Whether to apply augmentations (for training)
    """
    
    def __init__(
        self,
        csv_file: str,
        transform: Optional[Callable] = None,
        augment: bool = False
    ):
        self.data = pd.read_csv(csv_file)
        self.transform = transform
        self.augment = augment

        # Convert weight column to float (handle string weights like ".700")
        self.data['weight'] = pd.to_numeric(self.data['weight'], errors='coerce')

        # Verify all images exist
        self.valid_indices = []
        for idx, row in self.data.iterrows():
            if Path(row['image_path']).exists():
                self.valid_indices.append(idx)

        self.data = self.data.iloc[self.valid_indices].reset_index(drop=True)

        print(f"Loaded dataset: {len(self.data)} valid samples")
        print(f"Weight range: {self.data['weight'].min():.2f}g - {self.data['weight'].max():.2f}g")
    
    def __len__(self) -> int:
        return len(self.data)
    
    def __getitem__(self, idx: int):
        """Get a single sample"""
        row = self.data.iloc[idx]
        
        # Load image
        image_path = row['image_path']
        image = Image.open(image_path).convert('RGB')
        
        # Convert to numpy for albumentations
        image = np.array(image)
        
        # Apply transforms/augmentations
        if self.transform is not None:
            transformed = self.transform(image=image)
            image = transformed['image']
        
        # Get weight (target)
        weight = torch.tensor(row['weight'], dtype=torch.float32)
        
        # Additional metadata
        metadata = {
            'id': idx,
            'title': row.get('title', 'Unknown'),
            'metal': row.get('metal', 'Unknown'),
            'source': row.get('source', 'Unknown')
        }
        
        return image, weight, metadata
    
    def get_statistics(self):
        """Calculate dataset statistics"""
        weights = self.data['weight'].values
        return {
            'mean': np.mean(weights),
            'std': np.std(weights),
            'min': np.min(weights),
            'max': np.max(weights),
            'median': np.median(weights),
            'q25': np.percentile(weights, 25),
            'q75': np.percentile(weights, 75)
        }


def create_data_splits(
    csv_file: str,
    train_ratio: float = 0.8,
    val_ratio: float = 0.1,
    test_ratio: float = 0.1,
    random_seed: int = 42
):
    """
    Split dataset into train, validation, and test sets
    
    Returns:
        train_df, val_df, test_df
    """
    df = pd.read_csv(csv_file)
    
    # Shuffle
    df = df.sample(frac=1, random_state=random_seed).reset_index(drop=True)
    
    # Calculate split indices
    n = len(df)
    train_end = int(n * train_ratio)
    val_end = train_end + int(n * val_ratio)
    
    train_df = df[:train_end]
    val_df = df[train_end:val_end]
    test_df = df[val_end:]
    
    print(f"Data splits:")
    print(f"  Train: {len(train_df)} samples")
    print(f"  Val: {len(val_df)} samples")
    print(f"  Test: {len(test_df)} samples")
    
    return train_df, val_df, test_df


if __name__ == "__main__":
    # Test dataset loading
    dataset = JewelryWeightDataset("data/dataset.csv")
    print(f"\nDataset size: {len(dataset)}")
    
    # Get statistics
    stats = dataset.get_statistics()
    print("\nWeight statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value:.2f}g")
    
    # Test loading a sample
    if len(dataset) > 0:
        image, weight, metadata = dataset[0]
        print(f"\nSample:")
        print(f"  Title: {metadata['title']}")
        print(f"  Weight: {weight:.2f}g")
        print(f"  Metal: {metadata['metal']}")
