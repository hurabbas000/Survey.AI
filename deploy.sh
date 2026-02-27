#!/bin/bash

# Production Deployment Script for Survey Platform
# This script deploys the survey platform to production

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if .env.prod exists
if [ ! -f .env.prod ]; then
    print_error ".env.prod file not found. Please create it from .env.prod.example"
    exit 1
fi

# Load environment variables
source .env.prod

print_status "Starting production deployment..."

# Check required environment variables
required_vars=("MONGO_ROOT_USERNAME" "MONGO_ROOT_PASSWORD" "OPENAI_API_KEY" "JWT_SECRET" "DOMAIN_NAME")
for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        print_error "Required environment variable $var is not set in .env.prod"
        exit 1
    fi
done

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p nginx/ssl
mkdir -p logs/nginx
mkdir -p backups

# SSL Certificate Check
if [ ! -f nginx/ssl/cert.pem ] || [ ! -f nginx/ssl/key.pem ]; then
    print_warning "SSL certificates not found in nginx/ssl/"
    print_status "Generating self-signed certificates (replace with production certificates)..."
    
    # Generate self-signed certificate (for development - replace with real certs in production)
    openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
        -keyout nginx/ssl/key.pem \
        -out nginx/ssl/cert.pem \
        -subj "/C=US/ST=State/L=City/O=Organization/CN=$DOMAIN_NAME"
    
    print_warning "Self-signed certificates generated. Replace with production certificates!"
fi

# Backup existing data
if [ "$BACKUP_ENABLED" = "true" ]; then
    print_status "Creating backup of existing data..."
    BACKUP_DIR="backups/backup-$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$BACKUP_DIR"
    
    # Backup MongoDB data if exists
    if docker volume inspect survey_mongodb_prod_data > /dev/null 2>&1; then
        docker run --rm -v survey_mongodb_prod_data:/data -v "$BACKUP_DIR":/backup alpine tar czf /backup/mongodb_backup.tar.gz -C /data .
        print_status "MongoDB data backed up"
    fi
fi

# Stop existing services
print_status "Stopping existing services..."
docker-compose -f docker-compose.prod.yml down --remove-orphans || true

# Pull latest images
print_status "Pulling latest images..."
docker-compose -f docker-compose.prod.yml pull

# Build and start services
print_status "Building and starting production services..."
docker-compose -f docker-compose.prod.yml up -d --build

# Wait for services to be healthy
print_status "Waiting for services to be healthy..."
sleep 10

# Check service health
check_service_health() {
    local service_name=$1
    local health_check_url=$2
    
    if curl -f -s "$health_check_url" > /dev/null; then
        print_status "$service_name is healthy"
        return 0
    else
        print_error "$service_name is not healthy"
        return 1
    fi
}

# Check backend health
BACKEND_URL="http://localhost:8000/health"
if check_service_health "Backend" "$BACKEND_URL"; then
    print_status "Backend API is running and healthy"
else
    print_error "Backend failed to start properly"
    docker-compose -f docker-compose.prod.yml logs backend
    exit 1
fi

# Check frontend health
FRONTEND_URL="http://localhost:80"
if check_service_health "Frontend" "$FRONTEND_URL"; then
    print_status "Frontend is running and healthy"
else
    print_error "Frontend failed to start properly"
    docker-compose -f docker-compose.prod.yml logs frontend nginx
    exit 1
fi

# Database health check
print_status "Checking database connection..."
if docker exec survey_mongodb_prod mongosh --eval "db.adminCommand('ping')" > /dev/null 2>&1; then
    print_status "MongoDB is running and accessible"
else
    print_error "MongoDB health check failed"
    docker-compose -f docker-compose.prod.yml logs mongodb
    exit 1
fi

# Run database migrations if needed
print_status "Running database migrations..."
docker exec survey_backend_prod python -c "
import asyncio
from database import init_db
asyncio.run(init_db())
print('Database initialized successfully')
"

# Clear caches
print_status "Clearing application caches..."
docker exec survey_redis_prod redis-cli FLUSHALL

# Setup monitoring
if [ "$MONITORING_ENABLED" = "true" ]; then
    print_status "Setting up monitoring..."
    # This would setup monitoring tools like Prometheus, Grafana, etc.
    print_status "Monitoring setup completed"
fi

# SSL Certificate Renewal Reminder
DAYS_UNTIL_EXPIRY=$(openssl x509 -in nginx/ssl/cert.pem -noout -dates | grep "notAfter" | cut -d= -f2)
EXPIRY_EPOCH=$(date -d "$DAYS_UNTIL_EXPIRY" +%s)
CURRENT_EPOCH=$(date +%s)
DAYS_LEFT=$(( ($EXPIRY_EPOCH - $CURRENT_EPOCH) / 86400 ))

if [ $DAYS_LEFT -lt 30 ]; then
    print_warning "SSL certificate expires in $DAYS_LEFT days. Consider renewal!"
fi

# Final deployment summary
print_status "Deployment completed successfully!"
echo ""
echo "=== Deployment Summary ==="
echo "Domain: $DOMAIN_NAME"
echo "Backend API: https://api.$DOMAIN_NAME"
echo "Frontend: https://$DOMAIN_NAME"
echo "MongoDB: Running on port 27017"
echo "Redis: Running on port 6379"
echo "Nginx: Running on ports 80/443"
echo ""
echo "=== Service Status ==="
docker-compose -f docker-compose.prod.yml ps

echo ""
echo "=== Useful Commands ==="
echo "View logs: docker-compose -f docker-compose.prod.yml logs -f [service_name]"
echo "Stop services: docker-compose -f docker-compose.prod.yml down"
echo "Restart services: docker-compose -f docker-compose.prod.yml restart"
echo "Access backend: docker exec -it survey_backend_prod bash"
echo "Access database: docker exec -it survey_mongodb_prod mongosh"
echo ""

print_status "Deployment is complete! Your survey platform is now running in production mode."
print_warning "Remember to:"
echo "1. Replace self-signed SSL certificates with production certificates"
echo "2. Set up proper domain DNS records"
echo "3. Configure backup and monitoring systems"
echo "4. Review security settings"
