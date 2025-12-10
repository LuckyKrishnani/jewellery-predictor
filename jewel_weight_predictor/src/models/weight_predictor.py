"""
Jewelry Weight Predictor Model
Uses state-of-the-art ConvNeXt architecture for weight regression
"""

import torch
import torch.nn as nn
import timm
from typing import Optional


class JewelryWeightPredictor(nn.Module):
    """
    Weight prediction model using pretrained backbone
    
    Supports multiple architectures:
    - convnext_tiny: ConvNeXt Tiny (2025 SOTA, efficient)
    - convnext_small: ConvNeXt Small (more capacity)
    - efficientnet_b3: EfficientNet B3 (alternative)
    - resnet50: ResNet50 (baseline)
    """
    
    def __init__(
        self,
        architecture: str = 'convnext_tiny',
        pretrained: bool = True,
        dropout: float = 0.3,
        freeze_backbone: bool = False
    ):
        super().__init__()
        
        self.architecture = architecture
        
        # Load pretrained backbone
        self.backbone = timm.create_model(
            architecture,
            pretrained=pretrained,
            num_classes=0,  # Remove classification head
            global_pool='avg'
        )
        
        # Get feature dimension
        with torch.no_grad():
            dummy_input = torch.randn(1, 3, 224, 224)
            features = self.backbone(dummy_input)
            feature_dim = features.shape[1]
        
        print(f"Loaded {architecture} backbone")
        print(f"Feature dimension: {feature_dim}")
        
        # Freeze backbone if requested
        if freeze_backbone:
            for param in self.backbone.parameters():
                param.requires_grad = False
            print("Backbone frozen")
        
        # Regression head - Pure Linear Regression (single layer, no activation)
        self.regression_head = nn.Linear(feature_dim, 1)
        
        # Initialize regression head
        self._init_regression_head()
    
    def _init_regression_head(self):
        """Initialize regression head weights"""
        for m in self.regression_head.modules():
            if isinstance(m, nn.Linear):
                nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass
        
        Args:
            x: Input images [B, 3, H, W]
        
        Returns:
            Predicted weights [B, 1]
        """
        # Extract features
        features = self.backbone(x)
        
        # Predict weight
        weight = self.regression_head(features)
        
        return weight.squeeze(-1)  # [B]
    
    def extract_features(self, x: torch.Tensor) -> torch.Tensor:
        """Extract features without regression head"""
        return self.backbone(x)
    
    def get_num_params(self):
        """Get number of parameters"""
        total = sum(p.numel() for p in self.parameters())
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        return {
            'total': total,
            'trainable': trainable,
            'frozen': total - trainable
        }


def create_model(config: dict) -> JewelryWeightPredictor:
    """
    Create model from configuration
    
    Args:
        config: Model configuration dict
    
    Returns:
        JewelryWeightPredictor model
    """
    model = JewelryWeightPredictor(
        architecture=config.get('architecture', 'convnext_tiny'),
        pretrained=config.get('pretrained', True),
        dropout=config.get('dropout', 0.3),
        freeze_backbone=config.get('freeze_backbone', False)
    )
    
    # Print model info
    params = model.get_num_params()
    print(f"\nModel Parameters:")
    print(f"  Total: {params['total']:,}")
    print(f"  Trainable: {params['trainable']:,}")
    print(f"  Frozen: {params['frozen']:,}")
    
    return model


if __name__ == "__main__":
    # Test model creation
    print("Testing model architectures...\n")
    
    architectures = ['convnext_tiny', 'efficientnet_b3', 'resnet50']
    
    for arch in architectures:
        print(f"\n{'='*60}")
        print(f"Testing {arch}")
        print('='*60)
        
        config = {
            'architecture': arch,
            'pretrained': True,
            'dropout': 0.3,
            'freeze_backbone': False
        }
        
        model = create_model(config)
        
        # Test forward pass
        dummy_input = torch.randn(2, 3, 224, 224)
        output = model(dummy_input)
        print(f"\nInput shape: {dummy_input.shape}")
        print(f"Output shape: {output.shape}")
        print(f"Output: {output}")
        
        # Test feature extraction
        features = model.extract_features(dummy_input)
        print(f"Feature shape: {features.shape}")
