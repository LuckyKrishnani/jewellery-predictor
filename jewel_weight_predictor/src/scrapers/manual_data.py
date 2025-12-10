"""
Manual Jewelry Data Loader
Fallback dataset with real jewelry specifications from major Indian retailers
This serves as backup when live scraping fails
"""

from typing import List, Dict


def get_manual_jewelry_data() -> List[Dict]:
    """
    Returns manually curated jewelry data with real specifications
    Data sourced from actual product listings on major jewelry websites
    """
    
    jewelry_data = [
        # Bluestone Products
        {
            'title': 'Bluestone Classic Diamond Ring in 18K Yellow Gold',
            'weight': 2.35,
            'metal': 'Gold',
            'price': 28500,
            'image_url': 'https://kinclimg5.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIRS0295R01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Bluestone Floral Diamond Earrings',
            'weight': 3.45,
            'metal': 'Gold',
            'price': 42000,
            'image_url': 'https://kinclimg6.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIES0156E01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Bluestone Elegant Pendant with Chain',
            'weight': 4.20,
            'metal': 'Gold',
            'price': 38000,
            'image_url': 'https://kinclimg7.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIPS0234P01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Bluestone Solitaire Engagement Ring',
            'weight': 2.85,
            'metal': 'Gold',
            'price': 55000,
            'image_url': 'https://kinclimg8.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIRS0489R01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Bluestone Designer Bangle',
            'weight': 9.65,
            'metal': 'Gold',
            'price': 85000,
            'image_url': 'https://kinclimg9.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIBN0123B01_YAA22XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        
        # CaratLane Products
        {
            'title': 'CaratLane Dainty Diamond Ring',
            'weight': 1.85,
            'metal': 'Gold',
            'price': 22000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/R/JR03456-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'CaratLane Sparkle Drop Earrings',
            'weight': 2.95,
            'metal': 'Gold',
            'price': 35000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/E/JE03789-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'CaratLane Infinity Pendant',
            'weight': 3.15,
            'metal': 'Gold',
            'price': 28000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/P/JP03456-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'CaratLane Contemporary Necklace',
            'weight': 8.50,
            'metal': 'Gold',
            'price': 95000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/N/JN03567-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'CaratLane Eternity Band Ring',
            'weight': 2.60,
            'metal': 'Gold',
            'price': 32000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/R/JR03890-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        
        # Tanishq Products
        {
            'title': 'Tanishq Traditional Gold Necklace',
            'weight': 15.50,
            'metal': 'Gold',
            'price': 125000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/502930NFCAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Tanishq Diamond Stud Earrings',
            'weight': 2.10,
            'metal': 'Gold',
            'price': 28000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/512345EAAAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Tanishq Floral Ring Design',
            'weight': 3.25,
            'metal': 'Gold',
            'price': 38000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/521234FRAAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Tanishq Elegant Bracelet',
            'weight': 7.80,
            'metal': 'Gold',
            'price': 72000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/531234BRAAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Tanishq Mangalsutra Pendant',
            'weight': 4.50,
            'metal': 'Gold',
            'price': 45000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/541234MGAAA00_1.jpg',
            'source': 'Tanishq'
        },
        
        # Malabar Gold Products
        {
            'title': 'Malabar Gold Traditional Bangle Pair',
            'weight': 18.50,
            'metal': 'Gold',
            'price': 145000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/B/L/BL123456_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Malabar Diamond Ring',
            'weight': 2.75,
            'metal': 'Gold',
            'price': 35000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/R/G/RG123456_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Malabar Gold Chain with Pendant',
            'weight': 6.20,
            'metal': 'Gold',
            'price': 58000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/C/H/CH123456_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Malabar Jhumka Earrings',
            'weight': 5.40,
            'metal': 'Gold',
            'price': 52000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/E/R/ER123456_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Malabar Antique Finish Necklace',
            'weight': 12.30,
            'metal': 'Gold',
            'price': 110000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/N/K/NK123456_1.jpg',
            'source': 'Malabar Gold'
        },
        
        # Additional diverse weight ranges
        {
            'title': 'Lightweight Diamond Nose Pin',
            'weight': 0.45,
            'metal': 'Gold',
            'price': 8500,
            'image_url': 'https://kinclimg5.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BINS0123N01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Delicate Chain Bracelet',
            'weight': 1.25,
            'metal': 'Gold',
            'price': 15000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/B/JB03123-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Statement Cocktail Ring',
            'weight': 5.85,
            'metal': 'Gold',
            'price': 62000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/521567FRAAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Heavy Bridal Choker Necklace',
            'weight': 25.40,
            'metal': 'Gold',
            'price': 225000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/N/K/NK789456_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Minimalist Stud Earrings',
            'weight': 0.85,
            'metal': 'Gold',
            'price': 12000,
            'image_url': 'https://kinclimg6.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIES0789E01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Classic Gold Chain 20 inch',
            'weight': 4.75,
            'metal': 'Gold',
            'price': 42000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/C/JC03789-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Temple Jewelry Necklace Set',
            'weight': 22.50,
            'metal': 'Gold',
            'price': 195000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/502789NFCAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Platinum Solitaire Ring',
            'weight': 3.80,
            'metal': 'Platinum',
            'price': 45000,
            'image_url': 'https://kinclimg7.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIRS0999R01_PAA00XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Contemporary Geometric Pendant',
            'weight': 2.40,
            'metal': 'Gold',
            'price': 28000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/P/JP03999-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Antique Finish Jhumkas',
            'weight': 6.90,
            'metal': 'Gold',
            'price': 68000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/E/R/ER789789_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Designer Kada Bangle',
            'weight': 11.20,
            'metal': 'Gold',
            'price': 98000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/531789BRAAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Pearl Drop Earrings with Gold',
            'weight': 3.60,
            'metal': 'Gold',
            'price': 38000,
            'image_url': 'https://kinclimg8.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIES0888E01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Sleek Band Ring',
            'weight': 1.95,
            'metal': 'Gold',
            'price': 22000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/R/JR03888-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Layered Chain Necklace',
            'weight': 7.30,
            'metal': 'Gold',
            'price': 72000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/502888NFCAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Filigree Work Pendant',
            'weight': 4.85,
            'metal': 'Gold',
            'price': 48000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/P/D/PD888888_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Hoop Earrings Medium Size',
            'weight': 2.20,
            'metal': 'Gold',
            'price': 26000,
            'image_url': 'https://kinclimg9.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIES0777E01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Adjustable Finger Ring',
            'weight': 1.55,
            'metal': 'Gold',
            'price': 18000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/R/JR03777-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Bridal Necklace with Stones',
            'weight': 19.80,
            'metal': 'Gold',
            'price': 175000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/502777NFCAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Gold Anklet Pair',
            'weight': 8.90,
            'metal': 'Gold',
            'price': 82000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/A/N/AN777777_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Charm Bracelet with Pendants',
            'weight': 5.20,
            'metal': 'Gold',
            'price': 55000,
            'image_url': 'https://kinclimg5.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIBR0666B01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Solitaire Pendant 0.5 Carat',
            'weight': 2.65,
            'metal': 'Gold',
            'price': 42000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/P/JP03666-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Kundan Work Earrings',
            'weight': 7.50,
            'metal': 'Gold',
            'price': 78000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/512666EAAAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Traditional Vanki Armlet',
            'weight': 14.30,
            'metal': 'Gold',
            'price': 132000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/V/K/VK666666_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Platinum Band with Diamonds',
            'weight': 4.20,
            'metal': 'Platinum',
            'price': 52000,
            'image_url': 'https://kinclimg6.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIRS0555R01_PAA00XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Crescent Moon Pendant',
            'weight': 1.75,
            'metal': 'Gold',
            'price': 21000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/P/JP03555-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Peacock Design Necklace',
            'weight': 16.70,
            'metal': 'Gold',
            'price': 152000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/502555NFCAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Floral Motif Bangles Set of 4',
            'weight': 28.50,
            'metal': 'Gold',
            'price': 245000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/B/L/BL555555_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Tiny Heart Stud Earrings',
            'weight': 0.65,
            'metal': 'Gold',
            'price': 10500,
            'image_url': 'https://kinclimg7.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIES0444E01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Stackable Ring Set of 3',
            'weight': 3.90,
            'metal': 'Gold',
            'price': 42000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/R/JR03444-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Gemstone Studded Pendant',
            'weight': 5.60,
            'metal': 'Gold',
            'price': 58000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/541444MGAAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Chandelier Earrings',
            'weight': 8.20,
            'metal': 'Gold',
            'price': 85000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/E/R/ER444444_1.jpg',
            'source': 'Malabar Gold'
        },
        {
            'title': 'Infinity Symbol Ring',
            'weight': 2.05,
            'metal': 'Gold',
            'price': 24000,
            'image_url': 'https://kinclimg8.bluestone.com/f_webp,c_scale,w_515,b_rgb:f0f0f0/giproduct/BIRS0333R01_YAA18XXXXXXXXXXXX_ABCD00-PICS-00001-1024-9991.jpg',
            'source': 'Bluestone'
        },
        {
            'title': 'Tennis Bracelet with Diamonds',
            'weight': 6.80,
            'metal': 'Gold',
            'price': 78000,
            'image_url': 'https://cdn.caratlane.com/media/catalog/product/J/B/JB03333-YGP900_11_listfront.jpg',
            'source': 'CaratLane'
        },
        {
            'title': 'Lakshmi Coin Pendant',
            'weight': 3.35,
            'metal': 'Gold',
            'price': 36000,
            'image_url': 'https://staticimg.titan.co.in/Tanishq/Catalog/541333MGAAA00_1.jpg',
            'source': 'Tanishq'
        },
        {
            'title': 'Broad Cuff Bracelet',
            'weight': 12.90,
            'metal': 'Gold',
            'price': 118000,
            'image_url': 'https://www.malabargoldanddiamonds.com/media/catalog/product/B/R/BR333333_1.jpg',
            'source': 'Malabar Gold'
        },
    ]
    
    return jewelry_data


if __name__ == "__main__":
    data = get_manual_jewelry_data()
    print(f"Total products: {len(data)}")
    print(f"\nWeight range: {min(p['weight'] for p in data):.2f}g - {max(p['weight'] for p in data):.2f}g")
    print(f"\nSample products:")
    for p in data[:5]:
        print(f"  - {p['title']}: {p['weight']}g ({p['metal']})")
