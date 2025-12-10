"""
Main Orchestrator Script
Complete pipeline from data collection to model deployment
"""

import argparse
import sys
from pathlib import Path
import yaml

sys.path.append(str(Path(__file__).parent))

from src.scrapers.scraper_manager import ScraperManager
from src.train import Trainer
from src.evaluate import ModelEvaluator
from src.features_extractor import FeatureExtractor


def collect_data(config: dict):
    """Step 1: Collect jewelry data"""
    print("\n" + "="*80)
    print("STEP 1: DATA COLLECTION")
    print("="*80)
    
    manager = ScraperManager(
        images_dir=config['data']['images_dir'],
        dataset_path=config['data']['dataset_path']
    )
    
    df = manager.scrape_all(
        max_items=config['data']['max_items'],
        use_manual_fallback=True
    )
    
    stats = manager.get_dataset_statistics(df)
    
    print("\n✓ Data collection completed")
    print(f"  Total items: {stats['total_items']}")
    print(f"  Weight range: {stats['weight_min']:.2f}g - {stats['weight_max']:.2f}g")
    
    return df


def train_model(config: dict):
    """Step 2: Train the model"""
    print("\n" + "="*80)
    print("STEP 2: MODEL TRAINING")
    print("="*80)
    
    trainer = Trainer(config)
    trainer.train()
    
    print("\n✓ Model training completed")


def evaluate_model(config: dict):
    """Step 3: Evaluate the model"""
    print("\n" + "="*80)
    print("STEP 3: MODEL EVALUATION")
    print("="*80)
    
    checkpoint_path = Path(config['training']['checkpoint_dir']) / config['training']['best_model_name']
    
    if not checkpoint_path.exists():
        print(f"✗ Error: Model checkpoint not found at {checkpoint_path}")
        return
    
    evaluator = ModelEvaluator(config, str(checkpoint_path))
    metrics, predictions, targets = evaluator.evaluate()
    
    print("\n✓ Model evaluation completed")
    print(f"  Test RMSE: {metrics['RMSE']:.4f}g")
    print(f"  Test R²: {metrics['R²']:.4f}")


def extract_features(config: dict):
    """Step 4: Extract and analyze features"""
    print("\n" + "="*80)
    print("STEP 4: FEATURE EXTRACTION")
    print("="*80)
    
    extractor = FeatureExtractor()
    extractor.run_analysis()
    
    print("\n✓ Feature extraction completed")


def start_api(config: dict):
    """Step 5: Start the API server"""
    print("\n" + "="*80)
    print("STEP 5: STARTING API SERVER")
    print("="*80)
    
    import uvicorn
    
    print(f"\n✓ Starting API server at http://{config['api']['host']}:{config['api']['port']}")
    print(f"  Documentation: http://{config['api']['host']}:{config['api']['port']}/docs")
    
    uvicorn.run(
        "src.api:app",
        host=config['api']['host'],
        port=config['api']['port'],
        reload=config['api']['reload'],
        log_level=config['api']['log_level']
    )


def run_full_pipeline(config: dict):
    """Run the complete pipeline"""
    print("\n" + "="*80)
    print("JEWELRY WEIGHT PREDICTOR - FULL PIPELINE")
    print("="*80)
    
    # Step 1: Data collection
    collect_data(config)
    
    # Step 2: Train model
    train_model(config)
    
    # Step 3: Evaluate model
    evaluate_model(config)
    
    # Step 4: Extract features
    extract_features(config)
    
    print("\n" + "="*80)
    print("✓ FULL PIPELINE COMPLETED SUCCESSFULLY")
    print("="*80)
    print("\nNext steps:")
    print("  1. Review results in the 'results/' directory")
    print("  2. Start the API server: python main.py --api")
    print("  3. Test predictions: python src/predict.py <image_path> --budget <amount>")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Jewelry Weight Predictor - Enterprise ML System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full pipeline
  python main.py --all
  
  # Individual steps
  python main.py --collect-data
  python main.py --train
  python main.py --evaluate
  python main.py --extract-features
  
  # Start API server
  python main.py --api
        """
    )
    
    parser.add_argument('--all', action='store_true', help='Run full pipeline')
    parser.add_argument('--collect-data', action='store_true', help='Collect jewelry data')
    parser.add_argument('--train', action='store_true', help='Train the model')
    parser.add_argument('--evaluate', action='store_true', help='Evaluate the model')
    parser.add_argument('--extract-features', action='store_true', help='Extract and analyze features')
    parser.add_argument('--api', action='store_true', help='Start API server')
    parser.add_argument('--config', type=str, default='configs/default.yaml', help='Config file path')
    
    args = parser.parse_args()
    
    # Load config
    with open(args.config, 'r') as f:
        config = yaml.safe_load(f)
    
    # Execute based on arguments
    if args.all:
        run_full_pipeline(config)
    elif args.collect_data:
        collect_data(config)
    elif args.train:
        train_model(config)
    elif args.evaluate:
        evaluate_model(config)
    elif args.extract_features:
        extract_features(config)
    elif args.api:
        start_api(config)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
