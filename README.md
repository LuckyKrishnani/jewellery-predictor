# 💎 Jewelry Weight Predictor

Predicts the weight of a jewelry item from a single photo and estimates whether it fits a buyer's budget. It powers the weight-estimation module of my [AI-Powered Gold & Jewelry Assistant](https://github.com/LuckyKrishnani/AI-powered-gold-and-jewelry-assistant).

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

## ✨ Features

- **Image → weight regression** with a ConvNeXt backbone (via `timm`) on 224×224 images
- **Real-world dataset** collected from online jewelry retailers, split into train / validation / test sets
- **Weight-range classification** into five bands
- **Affordability engine** that turns predicted weight into a price, including making charges and tax
- **FastAPI service** with a simple web front end, packaged with Docker and docker-compose

## 🏗️ How it works

```
Photo ──► Preprocessing & augmentation (Albumentations)
      ──► ConvNeXt regression model (PyTorch)
      ──► Predicted weight + weight range
      ──► Price & affordability check ──► FastAPI response
```

## 🚀 Quick start

```bash
git clone https://github.com/LuckyKrishnani/jewellery-predictor.git
cd jewellery-predictor/jewel_weight_predictor
docker-compose up --build
```

## 📚 Documentation

- [Full project README](jewel_weight_predictor/README.md)
- [Architecture](jewel_weight_predictor/docs/architecture.md)
- [Deployment guide](jewel_weight_predictor/docs/deployment_guide.md)
- [User guide](jewel_weight_predictor/docs/user_guide.md)

## 👤 Author

**Lucky Soni** · [LinkedIn](https://www.linkedin.com/in/lucky-soni-ai) · [GitHub](https://github.com/LuckyKrishnani)
