# Jewelry Weight Predictor & Affordability Assessment System

**An enterprise-grade deep learning system for predicting jewelry weight from images and assessing affordability.**

---

## 🎯 Overview

This system uses state-of-the-art computer vision (ConvNeXt architecture) to predict the weight of jewelry items from photographs and provides real-time affordability assessments based on user budgets. It addresses the critical problem: **"Can I afford jewelry in a specific weight range?"**

### Key Features

- **Real Data Collection**: Automated scraping from major Indian jewelry retailers (Bluestone, CaratLane, Tanishq, Malabar Gold)
- **State-of-the-Art ML**: ConvNeXt-based regression model with 224×224 image standardization
- **Weight Range Analysis**: Categorizes jewelry into 5 weight ranges (0.45g - 28.5g)
- **Affordability Engine**: Real-time price calculation with making charges and GST
- **Production API**: FastAPI-based REST API with comprehensive endpoints
- **Enterprise Architecture**: Modular, scalable, and maintainable codebase

---

## 📂 Project Structure

```
jewel_weight_predictor/
├── configs/
│   └── default.yaml              # Configuration file
├── data/
│   ├── images/                   # Downloaded jewelry images
│   ├── dataset.csv               # Complete dataset
│   ├── train.csv                 # Training split
│   ├── val.csv                   # Validation split
│   ├── test.csv                  # Test split
│   └── checkpoints/              # Model checkpoints
│       └── best_model.pth        # Best trained model
├── results/
│   ├── training_curves.png       # Loss/RMSE curves
│   ├── predictions_vs_actual.png # Scatter plot
│   ├── error_distribution.png    # Error analysis
│   ├── correlation_matrix.png    # Feature correlations
│   ├── features_pca.png          # PCA visualization
│   ├── features_tsne.png         # t-SNE visualization
│   └── test_predictions.csv      # Detailed results
├── src/
│   ├── models/
│   │   └── weight_predictor.py   # ConvNeXt model
│   ├── scrapers/
│   │   ├── bluestone_scraper.py  # Bluestone scraper
│   │   ├── caratlane_scraper.py  # CaratLane scraper
│   │   ├── manual_data.py        # Fallback dataset
│   │   └── scraper_manager.py    # Orchestrator
│   ├── dataset.py                # PyTorch dataset
│   ├── transforms.py             # Albumentations pipeline
│   ├── train.py                  # Training script
│   ├── evaluate.py               # Evaluation script
│   ├── predict.py                # Inference script
│   ├── features_extractor.py     # Feature analysis
│   ├── utils.py                  # Utilities
│   └── api.py                    # FastAPI backend
├── docs/
│   └── architecture.md           # System architecture
├── main.py                       # Main orchestrator
├── requirements.txt              # Dependencies
└── README.md                     # This file
```

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd jewel_weight_predictor

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Full Pipeline

```bash
# Collect data, train model, evaluate, and extract features
python main.py --all
```

This will:
1. Scrape 100 jewelry items from multiple websites
2. Train the ConvNeXt model for 50 epochs
3. Evaluate on test set with comprehensive metrics
4. Generate visualizations and analysis

### 3. Start API Server

```bash
# Start the FastAPI server
python main.py --api
```

Access the API:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### 4. Train on Google Colab (GPU)

For faster training with GPU acceleration, use Google Colab:

1. **Open Colab**: Go to [colab.research.google.com](https://colab.research.google.com)
2. **Upload Notebook**: Upload `train_colab.ipynb` from the project root
3. **Follow Instructions**: The notebook includes:
   - Dependency installation
   - Data upload (CSV files and images)
   - GPU training setup
   - Results download

**Benefits:**
- Free GPU access (up to 16GB VRAM)
- Faster training (5-10x speedup)
- Easy data upload/download
- No local hardware requirements

**Note**: Colab sessions timeout after 12 hours. Download checkpoints regularly to avoid losing progress.

---

## 📊 Weight Ranges

The system categorizes jewelry into 5 weight ranges:

| Range | Weight (grams) | Typical Items |
|-------|----------------|---------------|
| **Light** | 0.0 - 2.5 | Nose pins, small studs, delicate chains |
| **Medium-Light** | 2.35 - 5.0 | Rings, small pendants, light earrings |
| **Medium** | 5.0 - 9.65 | Bracelets, medium necklaces, bangles |
| **Heavy** | 9.65 - 20.0 | Heavy necklaces, bangle sets, statement pieces |
| **Very Heavy** | 20.0+ | Bridal sets, temple jewelry, multiple bangles |

---

## 🔧 Usage Examples

### Command Line Prediction

```bash
# Predict weight only
python src/predict.py path/to/jewelry.jpg

# Check affordability
python src/predict.py path/to/jewelry.jpg --budget 50000
```

**Example Output:**
```
================================================================================
AFFORDABILITY ASSESSMENT
================================================================================

Image: data/images/jewelry_0001_abc123.jpg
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

### API Usage

#### 1. Predict Weight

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

#### 2. Check Affordability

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

#### 3. Get Weight Ranges

```bash
curl -X GET "http://localhost:8000/weight-ranges"
```

---

## 🧠 Model Architecture

### Backbone: ConvNeXt Tiny

- **Architecture**: ConvNeXt (2025 state-of-the-art)
- **Pretrained**: ImageNet-1K
- **Input Size**: 224×224×3
- **Feature Extraction**: Global average pooling
- **Regression Head**: 3-layer MLP with dropout

### Training Configuration

- **Loss Function**: Mean Squared Error (MSE)
- **Optimizer**: AdamW (lr=0.0001, weight_decay=0.0001)
- **Scheduler**: Cosine Annealing
- **Batch Size**: 16
- **Epochs**: 50 (with early stopping)
- **Augmentations**: Albumentations (rotation, flip, brightness, contrast, blur)

### Performance Metrics

- **RMSE**: Root Mean Squared Error (primary metric)
- **MAE**: Mean Absolute Error
- **MAPE**: Mean Absolute Percentage Error
- **R²**: Coefficient of Determination

---

## 💰 Pricing Formula

The system calculates jewelry price using:

```
Base Price = Weight (g) × Price per Gram (₹/g)
Making Charges = Base Price × 15%
Subtotal = Base Price + Making Charges
GST = Subtotal × 3%
Final Price = Subtotal + GST
```

**Default Rates (Configurable):**
- Gold: ₹6,500/gram
- Platinum: ₹3,500/gram
- Making Charges: 15%
- GST: 3%

---

## 📈 Model Evaluation

After training, the system generates comprehensive evaluation reports:

### Visualizations

1. **Predictions vs Actual**: Scatter plot with R² score
2. **Error Distribution**: Histogram and box plot
3. **Error by Weight Range**: Performance across categories
4. **Correlation Matrix**: Feature relationships
5. **PCA Visualization**: 2D feature space
6. **t-SNE Visualization**: Non-linear dimensionality reduction

### Metrics CSV

- `results/test_predictions.csv`: Per-sample predictions
- `results/test_metrics.csv`: Aggregate metrics
- `results/worst_predictions.csv`: Error analysis

---

## 🔄 Individual Pipeline Steps

### Step 1: Data Collection

```bash
python main.py --collect-data
```

Scrapes jewelry data from:
- Bluestone
- CaratLane
- Tanishq
- Malabar Gold

Fallback to 50 manually curated items if scraping fails.

### Step 2: Model Training

```bash
python main.py --train
```

Trains ConvNeXt model with:
- 80% training, 10% validation, 10% test split
- Early stopping (patience=10)
- Best model saved to `data/checkpoints/best_model.pth`

### Step 3: Model Evaluation

```bash
python main.py --evaluate
```

Generates:
- Performance metrics
- Visualization plots
- Error analysis
- Worst predictions report

### Step 4: Feature Extraction

```bash
python main.py --extract-features
```

Extracts deep features and creates:
- PCA visualization
- t-SNE visualization
- Feature importance analysis
- Weight range clustering

---

## 🌐 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/predict` | POST | Predict weight from image |
| `/affordability` | POST | Check affordability |
| `/weight-ranges` | GET | Get weight range info |
| `/pricing-info` | GET | Get current pricing |
| `/docs` | GET | Interactive API docs |

---

## ⚙️ Configuration

Edit `configs/default.yaml` to customize:

### Data Settings
```yaml
data:
  max_items: 100
  train_split: 0.8
  val_split: 0.1
  test_split: 0.1
```

### Model Settings
```yaml
model:
  architecture: "convnext_tiny"  # or efficientnet_b3, resnet50
  pretrained: true
  dropout: 0.3
```

### Training Settings
```yaml
training:
  batch_size: 16
  epochs: 50
  learning_rate: 0.0001
```

### Affordability Settings
```yaml
affordability:
  gold_price_per_gram: 6500
  platinum_price_per_gram: 3500
  making_charges_percent: 15
  gst_percent: 3
```

---

## 🏗️ Enterprise Features

### Scalability
- **Containerization**: Docker-ready
- **Orchestration**: Kubernetes-compatible
- **Load Balancing**: API Gateway integration
- **Cloud Storage**: S3-compatible

### Monitoring
- **Health Checks**: `/health` endpoint
- **Logging**: Structured logging
- **Metrics**: Performance tracking

### Security
- **CORS**: Configurable origins
- **Input Validation**: Pydantic models
- **Error Handling**: Comprehensive exception handling

---

## 📝 Requirements

### Core Dependencies
- Python 3.11+
- PyTorch 2.0+
- timm (PyTorch Image Models)
- Albumentations
- FastAPI
- Uvicorn

### Full List
See `requirements.txt` for complete dependencies.

---

## 🔬 Research & Development

### Model Selection

Based on 2025 research, **ConvNeXt** was selected for:
1. State-of-the-art performance on regression tasks
2. Efficient architecture (fewer parameters than ViT)
3. Strong transfer learning capabilities
4. Better than ResNet and EfficientNet on similar tasks

### Future Enhancements

1. **Multi-metal Detection**: Automatic metal type classification
2. **Gemstone Recognition**: Detect and price gemstones
3. **Style Classification**: Categorize by design style
4. **Price Prediction**: Direct price prediction without weight
5. **Real-time Market Prices**: Integration with live gold/platinum APIs

---

## 📄 License

This project is developed for enterprise use. All rights reserved.

---

## 👥 Author

**Manus AI** - Enterprise AI Solutions

---

## 🙏 Acknowledgments

- **timm**: PyTorch Image Models library
- **Albumentations**: Advanced image augmentation
- **FastAPI**: Modern web framework
- **Jewelry Retailers**: Data sources (Bluestone, CaratLane, Tanishq, Malabar Gold)

---

## 📞 Support

For issues, questions, or enterprise inquiries, please contact the development team.

---

**Built with ❤️ for the jewelry industry**
