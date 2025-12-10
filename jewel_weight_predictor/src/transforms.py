"""
Image Transforms and Augmentations
Uses Albumentations for advanced augmentation pipeline
"""

import albumentations as A
from albumentations.pytorch import ToTensorV2
import cv2


def get_train_transforms(image_size: int = 224):
    """
    Training transforms with augmentations
    
    Augmentations designed for jewelry images:
    - Geometric: rotation, flip (jewelry can be viewed from different angles)
    - Color: brightness, contrast (different lighting conditions)
    - Quality: blur, noise (different photo qualities)
    """
    return A.Compose([
        # Resize to target size
        A.Resize(image_size, image_size),
        
        # Geometric augmentations
        A.HorizontalFlip(p=0.5),
        A.VerticalFlip(p=0.2),
        A.Rotate(limit=15, p=0.5),
        A.ShiftScaleRotate(
            shift_limit=0.1,
            scale_limit=0.1,
            rotate_limit=15,
            p=0.5
        ),
        
        # Color augmentations
        A.RandomBrightnessContrast(
            brightness_limit=0.2,
            contrast_limit=0.2,
            p=0.5
        ),
        A.HueSaturationValue(
            hue_shift_limit=10,
            sat_shift_limit=20,
            val_shift_limit=10,
            p=0.3
        ),
        
        # Quality augmentations
        A.OneOf([
            A.MotionBlur(blur_limit=3, p=1.0),
            A.GaussianBlur(blur_limit=3, p=1.0),
            A.MedianBlur(blur_limit=3, p=1.0),
        ], p=0.3),
        
        A.OneOf([
            A.GaussNoise(var_limit=(10.0, 50.0), p=1.0),
            A.ISONoise(p=1.0),
        ], p=0.2),
        
        # Lighting effects
        A.RandomShadow(p=0.2),
        A.RandomFog(p=0.1),
        
        # Normalization (ImageNet stats)
        A.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225],
            max_pixel_value=255.0,
        ),
        
        # Convert to PyTorch tensor
        ToTensorV2(),
    ])


def get_val_transforms(image_size: int = 224):
    """
    Validation/Test transforms (no augmentation)
    """
    return A.Compose([
        A.Resize(image_size, image_size),
        A.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225],
            max_pixel_value=255.0,
        ),
        ToTensorV2(),
    ])


def get_inference_transforms(image_size: int = 224):
    """
    Inference transforms (same as validation)
    """
    return get_val_transforms(image_size)


class TransformConfig:
    """Configuration for transforms"""
    
    def __init__(self, image_size: int = 224):
        self.image_size = image_size
        self.train_transforms = get_train_transforms(image_size)
        self.val_transforms = get_val_transforms(image_size)
        self.inference_transforms = get_inference_transforms(image_size)
    
    def __repr__(self):
        return f"TransformConfig(image_size={self.image_size})"


if __name__ == "__main__":
    import numpy as np
    from PIL import Image
    
    # Create a dummy image
    dummy_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    # Test train transforms
    train_transform = get_train_transforms()
    transformed = train_transform(image=dummy_image)
    print(f"Train transform output shape: {transformed['image'].shape}")
    print(f"Train transform output dtype: {transformed['image'].dtype}")
    
    # Test val transforms
    val_transform = get_val_transforms()
    transformed = val_transform(image=dummy_image)
    print(f"Val transform output shape: {transformed['image'].shape}")
    print(f"Val transform output dtype: {transformed['image'].dtype}")
    
    print("\nTransforms configured successfully!")
