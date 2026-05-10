#!/bin/bash

# Docker Deployment Script for AI Text Summarizer
# This script builds and runs the app locally using Docker

echo "🚀 Building Docker image..."
docker build -t ai-text-summarizer:latest .

if [ $? -eq 0 ]; then
    echo "✓ Docker image built successfully"
    echo ""
    echo "🚀 Starting container..."
    docker run -d \
        -p 5000:5000 \
        --name ai-text-summarizer \
        -v "$(pwd)/uploads:/app/uploads" \
        ai-text-summarizer:latest
    
    echo "✓ Container started!"
    echo ""
    echo "🌐 Your app is running at: http://localhost:5000"
    echo ""
    echo "📋 To view logs: docker logs -f ai-text-summarizer"
    echo "🛑 To stop: docker stop ai-text-summarizer"
    echo "🗑️  To remove: docker rm ai-text-summarizer"
else
    echo "✗ Failed to build Docker image"
    exit 1
fi
