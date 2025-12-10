#!/bin/bash

# Jewelry Weight Predictor - Server Deployment Script
# This script deploys the application to a Linux server

set -e

echo "🚀 Starting Jewelry Weight Predictor Deployment"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose is not installed. Please install docker-compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data/checkpoints
mkdir -p data/images
mkdir -p results
mkdir -p logs

# Set proper permissions
chmod 755 data/checkpoints
chmod 755 data/images
chmod 755 results
chmod 755 logs

# Build and start the application
echo "🐳 Building Docker image..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for the service to be healthy
echo "⏳ Waiting for service to be healthy..."
max_attempts=30
attempt=1

while [ $attempt -le $max_attempts ]; do
    if curl -f http://localhost:8000/health &>/dev/null; then
        echo "✅ Service is healthy!"
        break
    fi

    echo "Attempt $attempt/$max_attempts: Service not ready yet..."
    sleep 10
    ((attempt++))
done

if [ $attempt -gt $max_attempts ]; then
    echo "❌ Service failed to start properly"
    docker-compose logs
    exit 1
fi

# Show status
echo ""
echo "🎉 Deployment completed successfully!"
echo ""
echo "📊 Service Status:"
docker-compose ps
echo ""
echo "🌐 API Endpoints:"
echo "  - Health Check: http://localhost:8000/health"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Predict: http://localhost:8000/predict"
echo "  - Affordability: http://localhost:8000/affordability"
echo ""
echo "📝 Useful commands:"
echo "  - View logs: docker-compose logs -f"
echo "  - Stop service: docker-compose down"
echo "  - Restart service: docker-compose restart"
echo ""
echo "🔧 To access the container:"
echo "  docker-compose exec jewelry-weight-predictor bash"
