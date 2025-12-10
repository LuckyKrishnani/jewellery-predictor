"""
Inference Script
Predict jewelry weight from a single image
"""

import torch
from PIL import Image
import numpy as np
from pathlib import Path
import yaml
import sys
import argparse

sys.path.append(str(Path(__file__).parent.parent))

from src.models.weight_predictor import create_model
from src.transforms import get_inference_transforms
from src.utils import load_checkpoint


class JewelryWeightInference:
    """Inference class for jewelry weight prediction"""
    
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
        
        # Transforms
        self.transform = get_inference_transforms(self.config['model']['input_size'])
        
        print(f"Model loaded from: {checkpoint_path}")
        print(f"Device: {self.device}")
    
    def preprocess_image(self, image_path: str) -> torch.Tensor:
        """Preprocess image for inference"""
        # Load image
        image = Image.open(image_path).convert('RGB')
        
        # Convert to numpy
        image = np.array(image)
        
        # Apply transforms
        transformed = self.transform(image=image)
        image_tensor = transformed['image']
        
        # Add batch dimension
        image_tensor = image_tensor.unsqueeze(0)
        
        return image_tensor
    
    def predict(self, image_path: str) -> dict:
        """
        Predict weight from image
        
        Args:
            image_path: Path to jewelry image
        
        Returns:
            Dictionary with prediction results
        """
        # Preprocess
        image_tensor = self.preprocess_image(image_path).to(self.device)
        
        # Predict
        with torch.no_grad():
            prediction = self.model(image_tensor)
        
        # Get weight
        predicted_weight = prediction.item()
        
        # Calculate price estimates (using config values)
        gold_price_per_gram = self.config['affordability']['gold_price_per_gram']
        making_charges_percent = self.config['affordability']['making_charges_percent']
        gst_percent = self.config['affordability']['gst_percent']
        
        # Base price
        base_price = predicted_weight * gold_price_per_gram
        
        # Making charges
        making_charges = base_price * (making_charges_percent / 100)
        
        # Total before GST
        total_before_gst = base_price + making_charges
        
        # GST
        gst = total_before_gst * (gst_percent / 100)
        
        # Final price
        final_price = total_before_gst + gst
        
        # Determine weight range
        weight_range = self._get_weight_range(predicted_weight)
        
        return {
            'predicted_weight_grams': round(predicted_weight, 2),
            'weight_range': weight_range,
            'price_breakdown': {
                'base_price_inr': round(base_price, 2),
                'making_charges_inr': round(making_charges, 2),
                'gst_inr': round(gst, 2),
                'total_price_inr': round(final_price, 2)
            },
            'assumptions': {
                'metal': 'Gold',
                'gold_price_per_gram_inr': gold_price_per_gram,
                'making_charges_percent': making_charges_percent,
                'gst_percent': gst_percent
            }
        }
    
    def _get_weight_range(self, weight: float) -> str:
        """Determine weight range category"""
        ranges = self.config['affordability']['weight_ranges']
        
        for range_info in ranges:
            if range_info['min'] <= weight < range_info['max']:
                return range_info['name']
        
        return 'Unknown'
    
    def check_affordability(self, image_path: str, budget: float) -> dict:
        """
        Check if jewelry is affordable within budget
        
        Args:
            image_path: Path to jewelry image
            budget: User's budget in INR
        
        Returns:
            Dictionary with affordability assessment
        """
        # Get prediction
        prediction = self.predict(image_path)
        
        # Check affordability
        total_price = prediction['price_breakdown']['total_price_inr']
        is_affordable = total_price <= budget
        
        return {
            **prediction,
            'budget_inr': budget,
            'is_affordable': is_affordable,
            'price_difference_inr': round(budget - total_price, 2),
            'affordability_status': 'Affordable' if is_affordable else 'Over Budget'
        }


def main():
    """Main inference function"""
    parser = argparse.ArgumentParser(description='Predict jewelry weight from image')
    parser.add_argument('image_path', type=str, help='Path to jewelry image')
    parser.add_argument('--budget', type=float, default=None, help='Budget in INR (optional)')
    parser.add_argument('--config', type=str, default='configs/default.yaml', help='Config file path')
    parser.add_argument('--checkpoint', type=str, default=None, help='Model checkpoint path')
    
    args = parser.parse_args()
    
    # Create inference object
    predictor = JewelryWeightInference(
        config_path=args.config,
        checkpoint_path=args.checkpoint
    )
    
    # Run prediction
    if args.budget is not None:
        result = predictor.check_affordability(args.image_path, args.budget)
        
        print("\n" + "="*80)
        print("AFFORDABILITY ASSESSMENT")
        print("="*80)
        print(f"\nImage: {args.image_path}")
        print(f"Predicted Weight: {result['predicted_weight_grams']}g ({result['weight_range']})")
        print(f"\nPrice Breakdown:")
        print(f"  Base Price:      ₹{result['price_breakdown']['base_price_inr']:,.2f}")
        print(f"  Making Charges:  ₹{result['price_breakdown']['making_charges_inr']:,.2f}")
        print(f"  GST:             ₹{result['price_breakdown']['gst_inr']:,.2f}")
        print(f"  Total Price:     ₹{result['price_breakdown']['total_price_inr']:,.2f}")
        print(f"\nYour Budget:       ₹{result['budget_inr']:,.2f}")
        print(f"Price Difference:  ₹{result['price_difference_inr']:,.2f}")
        print(f"\nStatus: {result['affordability_status']}")
        print("="*80)
    else:
        result = predictor.predict(args.image_path)
        
        print("\n" + "="*80)
        print("WEIGHT PREDICTION")
        print("="*80)
        print(f"\nImage: {args.image_path}")
        print(f"Predicted Weight: {result['predicted_weight_grams']}g ({result['weight_range']})")
        print(f"\nEstimated Price: ₹{result['price_breakdown']['total_price_inr']:,.2f}")
        print(f"\nPrice Breakdown:")
        print(f"  Base Price:      ₹{result['price_breakdown']['base_price_inr']:,.2f}")
        print(f"  Making Charges:  ₹{result['price_breakdown']['making_charges_inr']:,.2f}")
        print(f"  GST:             ₹{result['price_breakdown']['gst_inr']:,.2f}")
        print("="*80)


if __name__ == "__main__":
    main()
