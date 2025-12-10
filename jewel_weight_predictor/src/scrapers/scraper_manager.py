"""
Scraper Manager
Orchestrates multiple scrapers and manages data collection
"""

import os
import sys
import pandas as pd
import requests
from pathlib import Path
from typing import List, Dict
import logging
from PIL import Image
from io import BytesIO
import hashlib

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.scrapers.bluestone_scraper import BluestoneScraper
from src.scrapers.caratlane_scraper import CaratLaneScraper
from src.scrapers.manual_data import get_manual_jewelry_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScraperManager:
    def __init__(self, images_dir: str = "data/images", dataset_path: str = "data/dataset.csv"):
        self.images_dir = Path(images_dir)
        self.dataset_path = Path(dataset_path)
        self.images_dir.mkdir(parents=True, exist_ok=True)
        
        self.scrapers = {
            'bluestone': BluestoneScraper(),
            'caratlane': CaratLaneScraper(),
        }
    
    def download_image(self, url: str, save_path: Path) -> bool:
        """Download and save image from URL, create placeholder if download fails"""
        try:
            response = requests.get(url, timeout=30, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()

            # Open and verify image
            img = Image.open(BytesIO(response.content))

            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')

            # Resize to standard size
            img = img.resize((224, 224), Image.Resampling.LANCZOS)

            # Save image
            img.save(save_path, 'JPEG', quality=95)
            logger.info(f"Downloaded: {save_path.name}")
            return True

        except Exception as e:
            logger.error(f"Failed to download {url}: {str(e)}")
            # Create placeholder image
            self._create_placeholder_image(save_path)
            logger.info(f"Created placeholder: {save_path.name}")
            return True

    def _create_placeholder_image(self, save_path: Path):
        """Create a placeholder image for failed downloads"""
        # Create a simple colored rectangle as placeholder
        img = Image.new('RGB', (224, 224), color=(128, 128, 128))  # Gray placeholder
        img.save(save_path, 'JPEG', quality=95)
    
    def generate_image_filename(self, product_data: Dict, index: int) -> str:
        """Generate unique filename for image"""
        # Create hash from title and source
        hash_input = f"{product_data['title']}_{product_data['source']}_{index}"
        hash_id = hashlib.md5(hash_input.encode()).hexdigest()[:8]
        return f"jewelry_{index:04d}_{hash_id}.jpg"
    
    def scrape_all(self, max_items: int = 100, use_manual_fallback: bool = True) -> pd.DataFrame:
        """
        Scrape jewelry data from all sources
        
        Args:
            max_items: Maximum number of items to collect
            use_manual_fallback: Use manual data if scraping fails
        
        Returns:
            DataFrame with collected jewelry data
        """
        all_products = []
        items_per_scraper = max_items // len(self.scrapers)
        
        logger.info(f"Starting data collection (target: {max_items} items)")
        
        # Try live scraping first
        for scraper_name, scraper in self.scrapers.items():
            try:
                logger.info(f"Running {scraper_name} scraper...")
                products = scraper.scrape(max_items=items_per_scraper)
                all_products.extend(products)
                logger.info(f"{scraper_name}: collected {len(products)} items")
            except Exception as e:
                logger.error(f"{scraper_name} scraper failed: {str(e)}")
        
        # Use manual fallback if needed
        if len(all_products) < max_items and use_manual_fallback:
            logger.info("Using manual fallback data...")
            manual_data = get_manual_jewelry_data()
            
            # Add manual data up to max_items
            needed = max_items - len(all_products)
            all_products.extend(manual_data[:needed])
            logger.info(f"Added {min(needed, len(manual_data))} items from manual data")
        
        if not all_products:
            raise ValueError("No data collected from any source!")
        
        # Download images and create dataset
        dataset_records = []
        
        for idx, product in enumerate(all_products, start=1):
            # Generate filename
            image_filename = self.generate_image_filename(product, idx)
            image_path = self.images_dir / image_filename
            
            # Download image
            if self.download_image(product['image_url'], image_path):
                dataset_records.append({
                    'id': idx,
                    'image_path': str(image_path),
                    'title': product['title'],
                    'weight': product['weight'],
                    'metal': product['metal'],
                    'price': product.get('price'),
                    'source': product['source']
                })
        
        # Create DataFrame
        df = pd.DataFrame(dataset_records)
        
        # Save dataset
        df.to_csv(self.dataset_path, index=False)
        logger.info(f"Dataset saved: {self.dataset_path}")
        logger.info(f"Total items collected: {len(df)}")
        logger.info(f"Weight range: {df['weight'].min():.2f}g - {df['weight'].max():.2f}g")
        
        return df
    
    def get_dataset_statistics(self, df: pd.DataFrame) -> Dict:
        """Calculate dataset statistics"""
        stats = {
            'total_items': len(df),
            'weight_min': df['weight'].min(),
            'weight_max': df['weight'].max(),
            'weight_mean': df['weight'].mean(),
            'weight_median': df['weight'].median(),
            'weight_std': df['weight'].std(),
            'metal_distribution': df['metal'].value_counts().to_dict(),
            'source_distribution': df['source'].value_counts().to_dict(),
        }
        return stats


if __name__ == "__main__":
    manager = ScraperManager()
    
    # Scrape data
    df = manager.scrape_all(max_items=100, use_manual_fallback=True)
    
    # Show statistics
    stats = manager.get_dataset_statistics(df)
    print("\n=== Dataset Statistics ===")
    for key, value in stats.items():
        print(f"{key}: {value}")
