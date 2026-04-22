#!/bin/bash
# VideoForge Quick Start Script

echo "🎬 VideoForge - AI Video Creation Platform"
echo "============================================="
echo ""

# Check if Docker is available
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose found"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your API keys before running"
    echo ""
fi

# Create uploads directory
mkdir -p uploads exports

# Start all services
echo "🚀 Starting VideoForge services..."
echo ""
docker-compose up -d --build

if [ $? -ne 0 ]; then
    echo "❌ Failed to start services. Please check the error messages above."
    exit 1
fi

echo ""
echo "✅ VideoForge is now running!"
echo ""
echo "🌐 Access your services at:"
echo "   • Frontend: http://localhost:3000"
echo "   • Backend API: http://localhost:8000"
echo "   • API Documentation: http://localhost:8000/docs"
echo "   • Flower (Celery Monitor): http://localhost:5555"
echo "   • MinIO Console: http://localhost:9001 (minioadmin/minioadmin)"
echo ""
echo "📋 Useful commands:"
echo "   • View logs: docker-compose logs -f"
echo "   • Stop services: docker-compose down"
echo "   • Rebuild: docker-compose up -d --build"
echo ""
echo "🎉 Happy video creating!"
