# Deployment Guide

**Jewelry Weight Predictor - Production Deployment**

---

## 📋 Prerequisites

### System Requirements

- **OS**: Ubuntu 22.04 LTS or later
- **Python**: 3.11+
- **RAM**: Minimum 8GB (16GB recommended)
- **GPU**: Optional (CUDA-compatible for faster inference)
- **Storage**: 10GB free space

### Software Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3.11 python3.11-pip python3.11-venv -y

# Install system dependencies
sudo apt install libgl1-mesa-glx libglib2.0-0 -y
```

---

## 🚀 Quick Deployment

### 1. Clone/Download Project

```bash
# Navigate to project directory
cd jewel_weight_predictor

# Verify structure
ls -la
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows
```

### 3. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

### 4. Run Full Pipeline

```bash
# Execute complete pipeline
python main.py --all
```

This will:
1. Collect jewelry data (100 items)
2. Train ConvNeXt model (50 epochs)
3. Evaluate on test set
4. Generate visualizations

**Expected Duration**: 2-4 hours (depending on hardware)

### 5. Start API Server

```bash
# Start FastAPI server
python main.py --api
```

Access at: `http://localhost:8000`

### 6. Open Web Interface

```bash
# Serve frontend (in new terminal)
cd frontend
python -m http.server 8080
```

Access at: `http://localhost:8080`

---

## 🐳 Docker Deployment

### Build Docker Image

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run API
CMD ["python", "main.py", "--api"]
```

### Build and Run

```bash
# Build image
docker build -t jewelry-predictor:latest .

# Run container
docker run -p 8000:8000 -v $(pwd)/data:/app/data jewelry-predictor:latest
```

---

## ☸️ Kubernetes Deployment

### Deployment YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: jewelry-predictor
spec:
  replicas: 3
  selector:
    matchLabels:
      app: jewelry-predictor
  template:
    metadata:
      labels:
        app: jewelry-predictor
    spec:
      containers:
      - name: api
        image: jewelry-predictor:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        volumeMounts:
        - name: model-storage
          mountPath: /app/data/checkpoints
      volumes:
      - name: model-storage
        persistentVolumeClaim:
          claimName: model-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: jewelry-predictor-service
spec:
  selector:
    app: jewelry-predictor
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Deploy

```bash
# Apply deployment
kubectl apply -f deployment.yaml

# Check status
kubectl get pods
kubectl get services
```

---

## 🌐 Production Configuration

### Environment Variables

Create `.env` file:

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Model Configuration
MODEL_PATH=data/checkpoints/best_model.pth
DEVICE=cuda  # or cpu

# Pricing Configuration
GOLD_PRICE_PER_GRAM=6500
PLATINUM_PRICE_PER_GRAM=3500
MAKING_CHARGES_PERCENT=15
GST_PERCENT=3

# CORS Origins (comma-separated)
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### Update Configuration

Edit `configs/default.yaml`:

```yaml
api:
  host: "0.0.0.0"
  port: 8000
  reload: false  # Disable in production
  log_level: "warning"  # Reduce verbosity

affordability:
  gold_price_per_gram: 6500  # Update with current market price
  platinum_price_per_gram: 3500
```

---

## 🔒 Security Best Practices

### 1. HTTPS/SSL

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d yourdomain.com
```

### 2. API Authentication

Add authentication middleware in `src/api.py`:

```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

@app.post("/predict")
async def predict_weight(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    file: UploadFile = File(...)
):
    # Verify token
    if credentials.credentials != "your-secret-token":
        raise HTTPException(status_code=401, detail="Invalid token")
    # ... rest of code
```

### 3. Rate Limiting

```bash
# Install rate limiter
pip install slowapi

# Add to api.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/predict")
@limiter.limit("10/minute")
async def predict_weight(request: Request, ...):
    # ... code
```

---

## 📊 Monitoring & Logging

### 1. Application Logging

```python
# Add to api.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/api.log'),
        logging.StreamHandler()
    ]
)
```

### 2. Prometheus Metrics

```bash
# Install prometheus client
pip install prometheus-fastapi-instrumentator

# Add to api.py
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

### 3. Health Checks

Already implemented at `/health` endpoint.

---

## 🔄 Continuous Deployment

### GitHub Actions Workflow

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Build Docker image
      run: docker build -t jewelry-predictor:${{ github.sha }} .
    
    - name: Push to registry
      run: |
        echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
        docker push jewelry-predictor:${{ github.sha }}
    
    - name: Deploy to Kubernetes
      run: |
        kubectl set image deployment/jewelry-predictor api=jewelry-predictor:${{ github.sha }}
```

---

## 🧪 Testing

### Run Tests

```bash
# Unit tests
pytest tests/

# API tests
pytest tests/test_api.py

# Load testing
locust -f tests/load_test.py --host=http://localhost:8000
```

---

## 📈 Performance Optimization

### 1. Model Optimization

```python
# Convert to TorchScript for faster inference
model = torch.jit.script(model)
torch.jit.save(model, 'data/checkpoints/model_optimized.pt')
```

### 2. Caching

```python
# Add Redis caching
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from redis import asyncio as aioredis

@app.on_event("startup")
async def startup():
    redis = aioredis.from_url("redis://localhost")
    FastAPICache.init(RedisBackend(redis), prefix="jewelry-cache")
```

### 3. Load Balancing

Use NGINX as reverse proxy:

```nginx
upstream jewelry_api {
    server localhost:8000;
    server localhost:8001;
    server localhost:8002;
}

server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://jewelry_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🔧 Troubleshooting

### Common Issues

#### 1. Model Not Found

```bash
# Ensure model is trained
python main.py --train

# Verify checkpoint exists
ls -la data/checkpoints/best_model.pth
```

#### 2. CUDA Out of Memory

```yaml
# Reduce batch size in configs/default.yaml
training:
  batch_size: 8  # Reduce from 16
```

#### 3. API Not Accessible

```bash
# Check if port is in use
sudo netstat -tulpn | grep 8000

# Kill existing process
sudo kill -9 <PID>
```

#### 4. Image Upload Fails

```python
# Increase max file size in api.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    max_age=3600,
)

# In nginx
client_max_body_size 10M;
```

---

## 📞 Support

For deployment issues:
1. Check logs: `tail -f logs/api.log`
2. Verify configuration: `python -c "import yaml; print(yaml.safe_load(open('configs/default.yaml')))"`
3. Test API: `curl http://localhost:8000/health`

---

## 🎯 Production Checklist

- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] Model trained and checkpoint exists
- [ ] Configuration updated for production
- [ ] HTTPS/SSL configured
- [ ] Authentication implemented
- [ ] Rate limiting enabled
- [ ] Monitoring setup
- [ ] Backups configured
- [ ] Load testing completed
- [ ] Documentation reviewed

---

**Deployment completed successfully! 🚀**
