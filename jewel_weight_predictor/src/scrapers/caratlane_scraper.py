"""
CaratLane Jewelry Scraper
Scrapes jewelry products with real weights from CaratLane website
"""

import requests
from bs4 import BeautifulSoup
import time
import re
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CaratLaneScraper:
    def __init__(self, delay: int = 2, timeout: int = 30):
        self.base_url = "https://www.caratlane.com"
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def extract_weight(self, text: str) -> Optional[float]:
        """Extract weight in grams from text"""
        patterns = [
            r'(\d+\.?\d*)\s*(?:g|grams?|gm)',
            r'weight[:\s]+(\d+\.?\d*)',
            r'gross\s+weight[:\s]+(\d+\.?\d*)',
            r'net\s+weight[:\s]+(\d+\.?\d*)',
        ]
        
        text_lower = text.lower()
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    weight = float(match.group(1))
                    if 0.1 <= weight <= 100:
                        return weight
                except ValueError:
                    continue
        return None
    
    def scrape_product_page(self, url: str) -> Optional[Dict]:
        """Scrape individual product page"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = soup.find(['h1', 'h2'], class_=re.compile('product|title'))
            title = title.get_text(strip=True) if title else None
            
            # Extract weight from product details
            weight = None
            details = soup.find_all(['div', 'span', 'p', 'li'], string=re.compile('weight|gram', re.I))
            
            for detail in details:
                text = detail.get_text()
                weight = self.extract_weight(text)
                if weight:
                    break
            
            # Also check in structured data
            if not weight:
                scripts = soup.find_all('script', type='application/ld+json')
                for script in scripts:
                    weight = self.extract_weight(script.string or '')
                    if weight:
                        break
            
            # Extract metal type
            metal = 'Gold'
            metal_elem = soup.find(string=re.compile('platinum|gold|silver', re.I))
            if metal_elem and 'platinum' in metal_elem.lower():
                metal = 'Platinum'
            
            # Extract price
            price = None
            price_elem = soup.find(['span', 'div'], class_=re.compile('price|amount'))
            if price_elem:
                price_text = price_elem.get_text()
                price_match = re.search(r'[\d,]+', price_text.replace(',', ''))
                if price_match:
                    try:
                        price = float(price_match.group(0))
                    except ValueError:
                        pass
            
            # Extract image
            image_url = None
            img = soup.find('img', class_=re.compile('product|image'))
            if not img:
                img = soup.find('img', {'itemprop': 'image'})
            
            if img:
                image_url = img.get('src') or img.get('data-src')
                if image_url and not image_url.startswith('http'):
                    image_url = self.base_url + image_url
            
            if title and weight and image_url:
                return {
                    'title': title,
                    'weight': weight,
                    'metal': metal,
                    'price': price,
                    'image_url': image_url,
                    'source': 'CaratLane'
                }
        
        except Exception as e:
            logger.error(f"Error scraping {url}: {str(e)}")
        
        return None
    
    def scrape(self, max_items: int = 30) -> List[Dict]:
        """Scrape jewelry products from CaratLane"""
        products = []
        
        categories = [
            '/jewellery/rings',
            '/jewellery/earrings',
            '/jewellery/pendants',
            '/jewellery/bangles'
        ]
        
        logger.info(f"Starting CaratLane scraping (target: {max_items} items)")
        
        for category in categories:
            if len(products) >= max_items:
                break
            
            try:
                category_url = self.base_url + category
                response = self.session.get(category_url, timeout=self.timeout)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find product links
                product_links = soup.find_all('a', href=re.compile('/product/'))
                
                for link in product_links[:max_items - len(products)]:
                    product_url = link.get('href')
                    if not product_url.startswith('http'):
                        product_url = self.base_url + product_url
                    
                    product_data = self.scrape_product_page(product_url)
                    if product_data:
                        products.append(product_data)
                        logger.info(f"Scraped: {product_data['title'][:50]}... ({product_data['weight']}g)")
                    
                    time.sleep(self.delay)
                    
                    if len(products) >= max_items:
                        break
            
            except Exception as e:
                logger.error(f"Error scraping category {category}: {str(e)}")
                continue
        
        logger.info(f"CaratLane scraping completed: {len(products)} items")
        return products


if __name__ == "__main__":
    scraper = CaratLaneScraper()
    products = scraper.scrape(max_items=10)
    for p in products:
        print(f"{p['title']}: {p['weight']}g - {p['metal']}")
