
# Enterprise Jewelry Affordability Assessment System: Architecture

**Author:** Manus AI
**Date:** 2025-11-30

## 1. System Overview

This document outlines the architecture for an enterprise-grade system designed to predict the weight of jewelry from an image and assess its affordability for a user. The system is composed of several microservices and pipelines, ensuring scalability, maintainability, and robustness.

### 1.1. High-Level Architecture Diagram

The following diagram illustrates the major components and their interactions:

```mermaid
graph TD
    subgraph User Interface
        A[Web App / Mobile App] --> B{API Gateway}
    end

    subgraph Data & ML Platform
        C[Data Collection Pipeline] --> D[Data Lake / Storage]
        D --> E[ML Training Pipeline]
        E --> F[Model Registry]
    end

    subgraph Inference & Affordability Service
        B --> G[Inference Service]
        F --> G
        G --> H[Affordability Engine]
        I[External Price APIs] --> H
        H --> B
    end

    A -- Upload Image & Budget --> B
    B -- Prediction Request --> G
    G -- Get Latest Model --> F
    G -- Predict Weight --> G
    G -- Estimated Weight --> H
    H -- Get Market Prices --> I
    H -- Calculate Price --> H
    H -- Affordability Result --> B
    B -- Send Result --> A

    C -- Scrape Websites --> C
    C -- Store Raw Data & Images --> D
    E -- Read Data --> D
    E -- Train Model --> E
    E -- Save Trained Model --> F
```

## 2. Component Breakdown

### 2.1. Data Collection Pipeline

- **Purpose:** To gather real-world jewelry data (images, weights, metal types) from various e-commerce websites.
- **Technology:** Python, `requests`, `BeautifulSoup`, `Selenium` (for dynamic sites).
- **Process:**
    1.  A list of target websites is defined in a configuration file.
    2.  Scrapers for each site are implemented as modular Python classes.
    3.  A manager script orchestrates the scraping process, handling retries and delays.
    4.  Scraped images are downloaded, standardized (e.g., 224x224 JPEG), and stored in a cloud storage bucket (e.g., AWS S3).
    5.  Metadata (weight, title, source, etc.) is stored in a structured format (e.g., a CSV file or a database table).
    6.  A fallback mechanism uses a manually curated dataset if live scraping fails.

### 2.2. ML Training Pipeline

- **Purpose:** To train, evaluate, and version the weight prediction model.
- **Technology:** `PyTorch`, `timm`, `Albumentations`, `scikit-learn`.
- **Process:**
    1.  **Data Loading:** A `PyTorch Dataset` class loads images and their corresponding weights.
    2.  **Data Augmentation:** `Albumentations` is used to apply a rich set of augmentations to the training data, improving model generalization.
    3.  **Model Architecture:** A state-of-the-art `ConvNeXt` model, pretrained on ImageNet, is used as the backbone. A regression head is added to predict the weight.
    4.  **Training:** The model is trained using a mean squared error (MSE) loss function and the AdamW optimizer. A learning rate scheduler (e.g., Cosine Annealing) is used to optimize convergence.
    5.  **Evaluation:** The model's performance is evaluated using Root Mean Squared Error (RMSE) on a validation set.
    6.  **Versioning:** Trained models are saved to a Model Registry (e.g., MLflow, or a simple versioned storage), along with their performance metrics.

### 2.3. Inference Service

- **Purpose:** To provide real-time weight predictions for new jewelry images.
- **Technology:** `FastAPI`, `uvicorn`, `PyTorch`.
- **Process:**
    1.  A RESTful API endpoint (`/predict`) accepts an image file.
    2.  The service loads the best-performing model from the Model Registry.
    3.  The input image is preprocessed using the same transformations as the validation set.
    4.  The model predicts the weight.
    5.  The predicted weight is passed to the Affordability Engine.

### 2.4. Affordability Engine

- **Purpose:** To calculate the estimated price of a piece of jewelry and check it against a user's budget.
- **Technology:** Python.
- **Process:**
    1.  Receives the predicted weight from the Inference Service.
    2.  Fetches the latest market prices for metals (e.g., gold, platinum) from an external API or a database that is updated periodically.
    3.  Calculates the estimated price based on the formula:
        > `Estimated Price = (Predicted Weight * Price per Gram) + Making Charges + GST`
    4.  The `Making Charges` and `GST` (Goods and Services Tax) are configurable percentages.
    5.  Compares the `Estimated Price` with the user's provided budget.
    6.  Returns a response indicating whether the item is affordable, along with the estimated price and weight.

## 3. Deployment and Scalability

- **Containerization:** All services (Inference, Backend) will be containerized using `Docker` for portability and consistent environments.
- **Orchestration:** `Kubernetes` can be used to deploy and manage the containers, enabling auto-scaling of the Inference Service based on traffic.
- **API Gateway:** An API Gateway (e.g., Amazon API Gateway, NGINX) will be used to manage, secure, and route API requests.
- **Data Storage:** A scalable cloud storage solution like AWS S3 will be used for images and datasets. A managed database (e.g., Amazon RDS) can be used for structured metadata.


