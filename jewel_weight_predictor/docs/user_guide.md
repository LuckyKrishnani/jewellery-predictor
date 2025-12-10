# User Guide

**Jewelry Weight Predictor & Affordability Assessment System**

---

## 📖 Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Using the Web Interface](#using-the-web-interface)
4. [Using the Command Line](#using-the-command-line)
5. [Using the API](#using-the-api)
6. [Understanding Results](#understanding-results)
7. [FAQ](#faq)

---

## 🎯 Introduction

This system helps you determine if a piece of jewelry fits within your budget by:

1. **Analyzing** the jewelry image using AI
2. **Predicting** the weight in grams
3. **Calculating** the estimated price
4. **Comparing** with your budget

### How It Works

The system uses a deep learning model (ConvNeXt) trained on thousands of real jewelry images to predict weight. It then calculates the price based on:

- **Metal type** (Gold or Platinum)
- **Current market rates**
- **Making charges** (15% of base price)
- **GST** (3% of total)

---

## 🚀 Getting Started

### Prerequisites

- A jewelry image (JPEG, PNG)
- Your budget amount
- Internet connection (for API access)

### Quick Start

1. **Open the web interface**: Navigate to `http://localhost:8080` in your browser
2. **Upload an image**: Click or drag-and-drop a jewelry photo
3. **Enter your budget**: Type your budget in INR
4. **Select metal type**: Choose Gold or Platinum
5. **Click Calculate**: Get instant results!

---

## 🌐 Using the Web Interface

### Step-by-Step Guide

#### 1. Upload Jewelry Image

![Upload Section](../docs/images/upload_section.png)

- **Click** the upload area or "Choose Image" button
- **Drag and drop** an image directly
- **Supported formats**: JPEG, PNG, JPG
- **Recommended**: Clear, well-lit photos

**Tips for Best Results:**
- ✅ Use high-resolution images
- ✅ Ensure good lighting
- ✅ Center the jewelry in the frame
- ✅ Avoid blurry or dark photos
- ❌ Don't use images with multiple items

#### 2. Enter Your Budget

![Budget Input](../docs/images/budget_input.png)

- Type your budget in **Indian Rupees (₹)**
- Minimum: ₹1,000
- Example: `50000` for ₹50,000

#### 3. Select Metal Type

![Metal Selection](../docs/images/metal_select.png)

- **Gold**: Most common, higher price per gram
- **Platinum**: Rarer, different pricing

#### 4. Calculate Affordability

Click the **"Calculate Affordability"** button.

The system will:
1. Upload your image to the AI model
2. Analyze the jewelry features
3. Predict the weight
4. Calculate the price
5. Compare with your budget

**Processing Time**: 2-5 seconds

#### 5. View Results

![Results Display](../docs/images/results.png)

The results show:

**Status Badge:**
- 🟢 **Affordable ✓**: You can afford this jewelry
- 🔴 **Over Budget ✗**: Exceeds your budget

**Key Metrics:**
- **Predicted Weight**: Estimated weight in grams
- **Weight Range**: Category (Light, Medium, Heavy, etc.)
- **Estimated Price**: Total calculated price
- **Your Budget**: Your entered budget

**Price Breakdown:**
- **Base Price**: Weight × Price per gram
- **Making Charges**: 15% of base price
- **GST**: 3% of subtotal
- **Total Price**: Final amount

---

## 💻 Using the Command Line

### Basic Prediction

Predict weight only:

```bash
python src/predict.py path/to/jewelry.jpg
```

**Example:**
```bash
python src/predict.py data/images/jewelry_0001.jpg
```

**Output:**
```
================================================================================
WEIGHT PREDICTION
================================================================================

Image: data/images/jewelry_0001.jpg
Predicted Weight: 4.25g (Medium-Light)

Estimated Price: ₹32,721.81

Price Breakdown:
  Base Price:      ₹27,625.00
  Making Charges:  ₹4,143.75
  GST:             ₹953.06
================================================================================
```

### Affordability Check

Check if jewelry fits your budget:

```bash
python src/predict.py path/to/jewelry.jpg --budget 50000
```

**Example:**
```bash
python src/predict.py data/images/jewelry_0001.jpg --budget 50000
```

**Output:**
```
================================================================================
AFFORDABILITY ASSESSMENT
================================================================================

Image: data/images/jewelry_0001.jpg
Predicted Weight: 4.25g (Medium-Light)

Price Breakdown:
  Base Price:      ₹27,625.00
  Making Charges:  ₹4,143.75
  GST:             ₹953.06
  Total Price:     ₹32,721.81

Your Budget:       ₹50,000.00
Price Difference:  ₹17,278.19

Status: Affordable ✓
================================================================================
```

### Advanced Options

```bash
# Use custom config file
python src/predict.py image.jpg --config configs/custom.yaml

# Use specific model checkpoint
python src/predict.py image.jpg --checkpoint data/checkpoints/model_v2.pth
```

---

## 🔌 Using the API

### API Endpoints

Base URL: `http://localhost:8000`

#### 1. Health Check

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "device": "cuda"
}
```

#### 2. Predict Weight

```bash
curl -X POST "http://localhost:8000/predict" \
  -F "file=@jewelry.jpg" \
  -F "metal=Gold"
```

**Response:**
```json
{
  "predicted_weight_grams": 4.25,
  "weight_range": "Medium-Light",
  "price_breakdown": {
    "base_price_inr": 27625.0,
    "making_charges_inr": 4143.75,
    "gst_inr": 953.06,
    "total_price_inr": 32721.81
  },
  "assumptions": {
    "metal": "Gold",
    "gold_price_per_gram_inr": 6500,
    "making_charges_percent": 15,
    "gst_percent": 3
  }
}
```

#### 3. Check Affordability

```bash
curl -X POST "http://localhost:8000/affordability" \
  -F "file=@jewelry.jpg" \
  -F "budget=50000" \
  -F "metal=Gold"
```

**Response:**
```json
{
  "predicted_weight_grams": 4.25,
  "weight_range": "Medium-Light",
  "price_breakdown": {
    "base_price_inr": 27625.0,
    "making_charges_inr": 4143.75,
    "gst_inr": 953.06,
    "total_price_inr": 32721.81
  },
  "budget_inr": 50000.0,
  "is_affordable": true,
  "price_difference_inr": 17278.19,
  "affordability_status": "Affordable ✓"
}
```

#### 4. Get Weight Ranges

```bash
curl http://localhost:8000/weight-ranges
```

**Response:**
```json
[
  {
    "name": "Light",
    "min_weight": 0.0,
    "max_weight": 2.5,
    "typical_items": ["Nose pins", "Small studs", "Delicate chains"]
  },
  {
    "name": "Medium-Light",
    "min_weight": 2.35,
    "max_weight": 5.0,
    "typical_items": ["Rings", "Small pendants", "Light earrings"]
  }
  // ... more ranges
]
```

#### 5. Get Pricing Info

```bash
curl http://localhost:8000/pricing-info
```

**Response:**
```json
{
  "gold_price_per_gram_inr": 6500,
  "platinum_price_per_gram_inr": 3500,
  "making_charges_percent": 15,
  "gst_percent": 3,
  "note": "Prices are configurable and can be updated based on market rates"
}
```

### Python API Client Example

```python
import requests

# Predict weight
with open('jewelry.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/predict',
        files={'file': f},
        data={'metal': 'Gold'}
    )

result = response.json()
print(f"Predicted weight: {result['predicted_weight_grams']}g")
print(f"Estimated price: ₹{result['price_breakdown']['total_price_inr']}")

# Check affordability
with open('jewelry.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/affordability',
        files={'file': f},
        data={'budget': 50000, 'metal': 'Gold'}
    )

result = response.json()
if result['is_affordable']:
    print(f"✓ Affordable! You can save ₹{result['price_difference_inr']}")
else:
    print(f"✗ Over budget by ₹{abs(result['price_difference_inr'])}")
```

---

## 📊 Understanding Results

### Weight Ranges Explained

| Range | Weight | Description | Examples |
|-------|--------|-------------|----------|
| **Light** | 0-2.5g | Minimal jewelry, everyday wear | Nose pins, tiny studs, thin chains |
| **Medium-Light** | 2.35-5g | Light accessories | Rings, small pendants, light earrings |
| **Medium** | 5-9.65g | Standard jewelry | Bracelets, medium necklaces, bangles |
| **Heavy** | 9.65-20g | Statement pieces | Heavy necklaces, bangle sets |
| **Very Heavy** | 20g+ | Bridal/ceremonial | Temple jewelry, bridal sets |

### Price Calculation Formula

```
Base Price = Weight (g) × Price per Gram (₹/g)
Making Charges = Base Price × 15%
Subtotal = Base Price + Making Charges
GST = Subtotal × 3%
Final Price = Subtotal + GST
```

**Example Calculation:**
```
Weight: 4.25g
Gold Price: ₹6,500/g

Base Price = 4.25 × 6,500 = ₹27,625
Making Charges = 27,625 × 0.15 = ₹4,143.75
Subtotal = 27,625 + 4,143.75 = ₹31,768.75
GST = 31,768.75 × 0.03 = ₹953.06
Final Price = 31,768.75 + 953.06 = ₹32,721.81
```

### Accuracy Expectations

The model provides estimates with:
- **Typical Error**: ±0.5-1.5 grams
- **R² Score**: ~0.85-0.95
- **Best Performance**: Medium weight range (5-10g)

**Factors Affecting Accuracy:**
- Image quality
- Lighting conditions
- Jewelry complexity
- Camera angle

---

## ❓ FAQ

### General Questions

**Q: How accurate is the weight prediction?**

A: The model achieves an average error of ±1 gram for most jewelry. Accuracy is highest for medium-weight items (5-10g) and may vary for very light (<1g) or very heavy (>20g) pieces.

**Q: Can I use this for any type of jewelry?**

A: Yes! The system works for rings, necklaces, earrings, bangles, pendants, and more. It's trained on diverse jewelry types from major Indian retailers.

**Q: Are the prices accurate?**

A: Prices are estimates based on configurable rates. Actual prices may vary based on:
- Current market rates
- Purity (18K, 22K, 24K)
- Design complexity
- Brand premium
- Gemstones (not included in calculation)

**Q: Can I update the gold/platinum prices?**

A: Yes! Edit `configs/default.yaml`:
```yaml
affordability:
  gold_price_per_gram: 6500  # Update this
  platinum_price_per_gram: 3500  # Update this
```

### Technical Questions

**Q: What image formats are supported?**

A: JPEG, PNG, and JPG. Images are automatically resized to 224×224 pixels.

**Q: Can I use this offline?**

A: Yes, once the model is trained. The API runs locally and doesn't require internet.

**Q: How do I retrain the model?**

A: Run `python main.py --train` to retrain with new data.

**Q: Can I add more jewelry data?**

A: Yes! Add images to `data/images/` and update `data/dataset.csv` with the format:
```
id,image_path,title,weight,metal,price,source
```

### Troubleshooting

**Q: The API returns "Model not loaded" error**

A: Train the model first: `python main.py --train`

**Q: Predictions seem inaccurate**

A: Ensure:
- High-quality, well-lit images
- Single jewelry item per image
- Model is trained on sufficient data

**Q: Web interface doesn't connect to API**

A: Check:
1. API is running: `curl http://localhost:8000/health`
2. Correct API URL in `frontend/index.html`
3. CORS is enabled in API

---

## 📞 Support

For additional help:
1. Check the [README](../README.md)
2. Review [Deployment Guide](deployment_guide.md)
3. Inspect API logs: `tail -f logs/api.log`

---

**Happy jewelry shopping! 💎**
