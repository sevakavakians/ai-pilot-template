# DEPLOYMENT SPECIFICATIONS

**Document Version**: 1.0  
**Last Updated**: 2025-11-10  
**Purpose**: Complete deployment specifications for HR-analysis system reconstruction

## Table of Contents

1. [Deployment Overview](#deployment-overview)
2. [Infrastructure Requirements](#infrastructure-requirements)
3. [Environment Setup](#environment-setup)
4. [Development Deployment](#development-deployment)
5. [Production Deployment](#production-deployment)
6. [Container Deployment](#container-deployment)
7. [Cloud Deployment Options](#cloud-deployment-options)
8. [Security Configuration](#security-configuration)
9. [Monitoring and Logging](#monitoring-and-logging)
10. [Backup and Recovery](#backup-and-recovery)
11. [Maintenance Procedures](#maintenance-procedures)
12. [Troubleshooting Guide](#troubleshooting-guide)

## Deployment Overview

### Deployment Architecture
The HR-analysis system supports multiple deployment patterns:

```yaml
Deployment Types:
  1. Local Development: Single machine with file-based data
  2. Single Server: Production deployment on dedicated server
  3. Container: Docker-based deployment
  4. Cloud: AWS/Azure/GCP deployment options
  
Architecture Pattern:
  - Single-tier application (combined frontend + backend)
  - File-based data storage (no external database)
  - In-memory data processing
  - Local file cache for performance
```

### Key Characteristics
```yaml
Stateless Design: 
  - No persistent sessions
  - Data loaded per request or cached in memory
  - Horizontal scaling possible with shared file storage
  
Resource Profile:
  - CPU: Moderate (analysis operations)
  - Memory: 2-8GB depending on dataset size
  - Storage: Minimal (<1GB for application + cache)
  - Network: Low bandwidth requirements
  
Deployment Complexity: Low to Medium
  - No database setup required
  - Minimal external dependencies
  - Self-contained Python application
```

## Infrastructure Requirements

### Minimum System Requirements

#### Hardware Specifications
```yaml
Development Environment:
  CPU: 2 cores, 2.0GHz+
  Memory: 4GB RAM
  Storage: 2GB free space
  Network: Internet access for dependencies
  
Production Environment:
  CPU: 4 cores, 2.5GHz+ 
  Memory: 8GB RAM (16GB recommended)
  Storage: 10GB free space (SSD recommended)
  Network: Stable network connection
  
Large Dataset Environment:
  CPU: 8+ cores, 3.0GHz+
  Memory: 16-32GB RAM
  Storage: 50GB+ SSD
  Network: High-speed network for file transfers
```

#### Operating System Support
```yaml
Supported Platforms:
  Linux:
    - Ubuntu 20.04 LTS+ (recommended)
    - CentOS 8+ / RHEL 8+
    - Debian 10+
    - Amazon Linux 2
    
  macOS:
    - macOS 10.15 (Catalina)+
    - Intel and Apple Silicon support
    
  Windows:
    - Windows 10/11
    - Windows Server 2019+
    
Recommended: Ubuntu 22.04 LTS for production deployments
```

### Software Prerequisites

#### Core Dependencies
```yaml
Python Runtime:
  Version: Python 3.9+ (3.11 recommended)
  Package Manager: pip 21.0+
  Virtual Environment: venv (recommended)
  
System Libraries:
  - build-essential (Linux)
  - curl, wget
  - git (for deployment)
  - unzip (for file processing)
  
Optional Dependencies:
  - nginx (reverse proxy)
  - systemd (service management)
  - supervisord (process management)
  - logrotate (log management)
```

#### Network Requirements
```yaml
Ports:
  Primary: 8000 (FastAPI application)
  Optional: 80, 443 (with reverse proxy)
  
Firewall Configuration:
  Inbound: Port 8000 (or 80/443)
  Outbound: HTTPS (443) for Python package downloads
  
Internal Network:
  No special requirements
  Can run on private networks
  No external API dependencies
```

## Environment Setup

### Python Environment Setup

#### Virtual Environment Creation
```bash
# Create virtual environment
python3 -m venv hr-analysis-env

# Activate virtual environment (Linux/macOS)
source hr-analysis-env/bin/activate

# Activate virtual environment (Windows)
hr-analysis-env\Scripts\activate

# Verify Python version
python --version  # Should be 3.9+
pip --version     # Should be 21.0+
```

#### Dependency Installation
```bash
# Update pip to latest version
pip install --upgrade pip

# Install core dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -r requirements-dev.txt

# Install web application dependencies
pip install -r requirements-webapp.txt

# Verify installation
python -m src.main --help
```

### Environment Variables

#### Required Configuration
```bash
# Data directory override (optional)
export HR_ANALYSIS_DATA_DIR=/path/to/data

# Cache directory override (optional) 
export HR_ANALYSIS_CACHE_DIR=/path/to/cache

# Log level configuration
export HR_ANALYSIS_LOG_LEVEL=INFO

# Application environment
export FASTAPI_ENV=production
```

#### Optional Configuration
```bash
# Server configuration
export FASTAPI_HOST=0.0.0.0
export FASTAPI_PORT=8000
export FASTAPI_WORKERS=4

# File upload limits
export MAX_UPLOAD_SIZE=100MB

# Cache settings
export CACHE_TTL=3600

# CORS origins (production)
export CORS_ORIGINS=https://yourcompany.com,https://app.yourcompany.com
```

### File System Preparation

#### Directory Structure Setup
```bash
# Create application directory
sudo mkdir -p /opt/hr-analysis
sudo chown $(whoami):$(whoami) /opt/hr-analysis
cd /opt/hr-analysis

# Clone or copy application code
git clone <repository-url> .
# OR
# tar -xzf hr-analysis.tar.gz

# Create data and cache directories
mkdir -p data cache reports logs

# Set appropriate permissions
chmod 755 data cache reports
chmod 644 data/*.csv  # If data files exist
```

#### File Permissions
```bash
# Application files
find . -type f -name "*.py" -exec chmod 644 {} \;
find . -type f -name "*.sh" -exec chmod 755 {} \;

# Configuration files
chmod 600 .env  # If using environment file

# Data directories
chmod 755 data cache reports logs
chmod 644 data/*.csv data/*.xlsx  # Data files

# Log files
touch logs/application.log
chmod 664 logs/application.log
```

## Development Deployment

### Local Development Setup

#### Quick Start Commands
```bash
# Initial setup
./init.sh

# Start development server
./run-webapp.sh

# Alternative: Direct uvicorn command
cd webapp/backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Verify deployment
curl http://localhost:8000/api/health
```

#### Development Configuration
```yaml
Server Settings:
  Host: 0.0.0.0 (bind to all interfaces)
  Port: 8000
  Reload: true (auto-reload on code changes)
  Workers: 1 (single process for debugging)
  Log Level: debug
  
CORS Settings:
  Allow Origins: ["*"] (permissive for development)
  Allow Credentials: true
  Allow Methods: ["*"]
  Allow Headers: ["*"]
  
File Upload:
  Max Size: 100MB
  Allowed Types: .csv, .xlsx, .xls, .numbers
  Temp Directory: System default
```

#### Development Tools
```bash
# Code quality tools
make lint     # Run flake8 and mypy
make format   # Format code with black
make test     # Run test suite

# Development server with auto-reload
make webapp   # Start development server

# CLI testing
make run      # Test CLI interface
./run.sh summary  # Test data loading
```

### Testing and Validation

#### Functional Testing
```bash
# Test data loading
./run.sh summary

# Test analysis commands
./run.sh analyze-candidacies --output /tmp/test-candidacy.json
./run.sh analyze-evaluations --output /tmp/test-evaluation.json

# Test web interface
curl http://localhost:8000/api/health
curl -X POST http://localhost:8000/api/auto-load-data
```

#### Performance Testing
```bash
# Memory usage monitoring
ps aux | grep python | grep main.py

# Load testing with curl
for i in {1..10}; do
  curl -s http://localhost:8000/api/analysis/candidacy > /dev/null &
done
wait

# File upload testing
curl -X POST -F "file=@data/test-file.csv" \
  http://localhost:8000/api/upload/candidacy
```

## Production Deployment

### Server Configuration

#### System Service Setup (systemd)
```bash
# Create service file
sudo tee /etc/systemd/system/hr-analysis.service << EOF
[Unit]
Description=HR Analysis Web Application
After=network.target

[Service]
Type=exec
User=hr-analysis
Group=hr-analysis
WorkingDirectory=/opt/hr-analysis
Environment=PATH=/opt/hr-analysis/hr-analysis-env/bin
ExecStart=/opt/hr-analysis/hr-analysis-env/bin/uvicorn webapp.backend.main:app --host 0.0.0.0 --port 8000 --workers 4
ExecReload=/bin/kill -HUP \$MAINPID
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable hr-analysis
sudo systemctl start hr-analysis

# Check service status
sudo systemctl status hr-analysis
```

#### User and Group Setup
```bash
# Create dedicated user
sudo useradd --system --home /opt/hr-analysis --shell /bin/bash hr-analysis

# Set directory ownership
sudo chown -R hr-analysis:hr-analysis /opt/hr-analysis

# Add to appropriate groups
sudo usermod -a -G www-data hr-analysis  # If using nginx
```

### Production Server Configuration

#### Uvicorn Production Settings
```python
# Production configuration in main.py
if __name__ == "__main__":
    import os
    import uvicorn
    
    # Production settings
    uvicorn.run(
        "main:app",
        host=os.getenv("FASTAPI_HOST", "0.0.0.0"),
        port=int(os.getenv("FASTAPI_PORT", 8000)),
        workers=int(os.getenv("FASTAPI_WORKERS", 4)),
        reload=False,  # Disable reload in production
        log_level=os.getenv("LOG_LEVEL", "warning"),
        access_log=True,
        server_header=False,  # Security: hide server info
        date_header=False     # Security: hide date header
    )
```

#### Environment Configuration
```bash
# Production environment file: /opt/hr-analysis/.env
FASTAPI_ENV=production
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
FASTAPI_WORKERS=4
HR_ANALYSIS_LOG_LEVEL=WARNING
CORS_ORIGINS=https://yourdomain.com
MAX_UPLOAD_SIZE=500MB
```

### Reverse Proxy Setup (nginx)

#### nginx Configuration
```nginx
# /etc/nginx/sites-available/hr-analysis
server {
    listen 80;
    server_name your-domain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    # SSL Configuration
    ssl_certificate /path/to/ssl/certificate.crt;
    ssl_certificate_key /path/to/ssl/private.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload";
    
    # File upload limits
    client_max_body_size 500M;
    
    # Proxy to FastAPI application
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts for large file uploads
        proxy_connect_timeout 60s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
    
    # Static file serving (optional optimization)
    location /static/ {
        alias /opt/hr-analysis/webapp/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Health check endpoint
    location = /health {
        access_log off;
        proxy_pass http://127.0.0.1:8000/api/health;
    }
}
```

#### Enable nginx Configuration
```bash
# Create symlink to enable site
sudo ln -s /etc/nginx/sites-available/hr-analysis /etc/nginx/sites-enabled/

# Test nginx configuration
sudo nginx -t

# Reload nginx
sudo systemctl reload nginx
```

### Load Balancer Configuration

#### Multiple Instance Deployment
```bash
# Run multiple instances on different ports
# Instance 1
uvicorn webapp.backend.main:app --host 127.0.0.1 --port 8001 --workers 2

# Instance 2  
uvicorn webapp.backend.main:app --host 127.0.0.1 --port 8002 --workers 2

# Instance 3
uvicorn webapp.backend.main:app --host 127.0.0.1 --port 8003 --workers 2
```

#### nginx Load Balancer Configuration
```nginx
# Upstream configuration
upstream hr_analysis_backend {
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
    
    # Health check
    keepalive 32;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    # ... SSL configuration ...
    
    location / {
        proxy_pass http://hr_analysis_backend;
        # ... proxy headers ...
    }
}
```

## Container Deployment

### Docker Configuration

#### Dockerfile
```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements*.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir -r requirements-webapp.txt

# Copy application code
COPY src/ ./src/
COPY webapp/ ./webapp/
COPY data/ ./data/
COPY *.py ./

# Create necessary directories
RUN mkdir -p cache reports logs && \
    chmod 755 cache reports logs

# Create non-root user
RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app

USER app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

# Start application
CMD ["uvicorn", "webapp.backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Docker Compose Configuration
```yaml
version: '3.8'

services:
  hr-analysis:
    build: .
    ports:
      - "8000:8000"
    environment:
      - FASTAPI_ENV=production
      - HR_ANALYSIS_LOG_LEVEL=INFO
    volumes:
      - ./data:/app/data
      - ./cache:/app/cache
      - ./reports:/app/reports
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - hr-analysis
    restart: unless-stopped
```

#### Container Build and Run
```bash
# Build Docker image
docker build -t hr-analysis:latest .

# Run with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs hr-analysis

# Health check
docker-compose exec hr-analysis curl http://localhost:8000/api/health
```

### Kubernetes Deployment

#### Deployment Manifest
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hr-analysis
  labels:
    app: hr-analysis
spec:
  replicas: 3
  selector:
    matchLabels:
      app: hr-analysis
  template:
    metadata:
      labels:
        app: hr-analysis
    spec:
      containers:
      - name: hr-analysis
        image: hr-analysis:latest
        ports:
        - containerPort: 8000
        env:
        - name: FASTAPI_ENV
          value: "production"
        - name: HR_ANALYSIS_LOG_LEVEL
          value: "INFO"
        resources:
          requests:
            memory: "2Gi"
            cpu: "500m"
          limits:
            memory: "4Gi" 
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
        volumeMounts:
        - name: data-volume
          mountPath: /app/data
        - name: cache-volume
          mountPath: /app/cache
      volumes:
      - name: data-volume
        persistentVolumeClaim:
          claimName: hr-analysis-data
      - name: cache-volume
        emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: hr-analysis-service
spec:
  selector:
    app: hr-analysis
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: ClusterIP
```

## Cloud Deployment Options

### AWS Deployment

#### EC2 Instance Deployment
```yaml
Instance Specifications:
  Type: t3.medium or t3.large
  OS: Ubuntu 22.04 LTS
  Storage: 20GB GP3 SSD
  Security Group: HTTP(80), HTTPS(443), SSH(22)
  
EBS Volume:
  Type: GP3
  Size: 50GB (for data and cache)
  Mount: /opt/hr-analysis/data
  
Elastic IP: Recommended for production
```

#### AWS ECS Deployment
```yaml
# Task Definition
{
  "family": "hr-analysis",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "hr-analysis",
      "image": "<account-id>.dkr.ecr.<region>.amazonaws.com/hr-analysis:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "FASTAPI_ENV",
          "value": "production"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/hr-analysis",
          "awslogs-region": "<region>",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Azure Deployment

#### Azure Container Instances
```yaml
Resource Group: hr-analysis-rg
Container Instance: hr-analysis-ci
  
Configuration:
  Image: hr-analysis:latest
  CPU: 1.0
  Memory: 2GB
  OS: Linux
  Restart Policy: Always
  
Networking:
  DNS Name: hr-analysis-<unique-id>
  Ports: 8000
  
Environment Variables:
  FASTAPI_ENV: production
  HR_ANALYSIS_LOG_LEVEL: INFO
```

#### Azure App Service
```yaml
App Service Plan: 
  Tier: Standard S1 or Premium P1v2
  OS: Linux
  
Application Settings:
  WEBSITES_PORT: 8000
  FASTAPI_ENV: production
  SCM_DO_BUILD_DURING_DEPLOYMENT: true
  
Deployment:
  Source: GitHub Actions or Azure DevOps
  Runtime: Python 3.11
```

### Google Cloud Platform

#### Cloud Run Deployment
```yaml
Service Configuration:
  Name: hr-analysis
  Region: us-central1
  Platform: managed
  
Container Settings:
  Image: gcr.io/<project-id>/hr-analysis:latest
  Port: 8000
  CPU: 1
  Memory: 2Gi
  
Scaling:
  Min Instances: 0
  Max Instances: 10
  Concurrency: 80
  
Environment Variables:
  FASTAPI_ENV: production
  HR_ANALYSIS_LOG_LEVEL: INFO
```

#### Compute Engine Deployment
```yaml
Instance Configuration:
  Machine Type: e2-medium
  OS: Ubuntu 22.04 LTS
  Boot Disk: 20GB SSD
  
Firewall Rules:
  - http-server (port 80)
  - https-server (port 443)
  - hr-analysis (port 8000)
  
Persistent Disk:
  Size: 50GB
  Type: SSD
  Mount: /opt/hr-analysis/data
```

## Security Configuration

### Application Security

#### CORS Configuration
```python
# Production CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://app.yourdomain.com"
    ],  # Restrict to specific domains
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Limit HTTP methods
    allow_headers=["Content-Type", "Authorization"],
)
```

#### File Upload Security
```python
# Enhanced upload validation
ALLOWED_EXTENSIONS = {'.csv', '.xlsx', '.xls', '.numbers'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB
UPLOAD_TIMEOUT = 300  # 5 minutes

# Content validation
def validate_file_upload(file: UploadFile):
    # Check file extension
    if not any(file.filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
        raise HTTPException(400, "Invalid file type")
    
    # Check file size
    if file.size > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large")
    
    # Validate content type
    content_type = file.content_type
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, "Invalid content type")
```

### System Security

#### Firewall Configuration (UFW)
```bash
# Enable UFW firewall
sudo ufw enable

# Allow SSH (adjust port as needed)
sudo ufw allow 22/tcp

# Allow HTTP and HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow application port (if not behind reverse proxy)
sudo ufw allow 8000/tcp

# Deny all other inbound traffic
sudo ufw default deny incoming
sudo ufw default allow outgoing
```

#### SSL/TLS Configuration
```bash
# Generate SSL certificate with Let's Encrypt
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com

# Auto-renewal setup
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Data Security

#### File Permissions
```bash
# Secure data directory
chmod 750 /opt/hr-analysis/data
chmod 640 /opt/hr-analysis/data/*.csv
chown hr-analysis:hr-analysis /opt/hr-analysis/data/*

# Secure cache directory
chmod 750 /opt/hr-analysis/cache
chown hr-analysis:hr-analysis /opt/hr-analysis/cache

# Secure log files
chmod 640 /opt/hr-analysis/logs/*.log
chown hr-analysis:adm /opt/hr-analysis/logs/*.log
```

#### Backup Encryption
```bash
# Encrypt data backups
tar -czf - /opt/hr-analysis/data | gpg --cipher-algo AES256 --compress-algo 1 --symmetric --output backup-$(date +%Y%m%d).tar.gz.gpg

# Decrypt backup
gpg --decrypt backup-20251110.tar.gz.gpg | tar -xzf -
```

## Monitoring and Logging

### Application Monitoring

#### Health Check Endpoint
```python
@app.get("/api/health")
async def health_check():
    """Enhanced health check with system metrics"""
    import psutil
    import time
    
    start_time = time.time()
    
    # Check memory usage
    memory = psutil.virtual_memory()
    
    # Check disk usage
    disk = psutil.disk_usage('/')
    
    # Check if data is loaded
    data_status = {
        "candidacy_loaded": candidacy_data is not None,
        "evaluation_loaded": evaluation_data is not None
    }
    
    response_time = time.time() - start_time
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "response_time_ms": round(response_time * 1000, 2),
        "memory_usage_percent": memory.percent,
        "disk_usage_percent": disk.percent,
        "data_status": data_status
    }
```

#### Metrics Collection
```python
# Add Prometheus metrics (optional)
from prometheus_client import Counter, Histogram, Gauge
import time

REQUEST_COUNT = Counter('requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_LATENCY = Histogram('request_duration_seconds', 'Request latency')
MEMORY_USAGE = Gauge('memory_usage_bytes', 'Memory usage in bytes')

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    # Record metrics
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path).inc()
    REQUEST_LATENCY.observe(process_time)
    
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

### Logging Configuration

#### Structured Logging Setup
```python
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        
        if hasattr(record, 'request_id'):
            log_entry['request_id'] = record.request_id
            
        return json.dumps(log_entry)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/opt/hr-analysis/logs/application.log'),
        logging.StreamHandler()
    ]
)

# JSON logging for production
if os.getenv('FASTAPI_ENV') == 'production':
    handler = logging.FileHandler('/opt/hr-analysis/logs/application.json')
    handler.setFormatter(JSONFormatter())
    logging.getLogger().addHandler(handler)
```

#### Log Rotation Configuration
```bash
# /etc/logrotate.d/hr-analysis
/opt/hr-analysis/logs/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    copytruncate
    postrotate
        systemctl reload hr-analysis
    endscript
}
```

### External Monitoring

#### systemd Service Monitoring
```bash
# Create monitoring script
#!/bin/bash
# /opt/hr-analysis/bin/monitor.sh

SERVICE="hr-analysis"
LOG_FILE="/opt/hr-analysis/logs/monitor.log"

if ! systemctl is-active --quiet $SERVICE; then
    echo "$(date): $SERVICE is not running. Attempting restart..." >> $LOG_FILE
    systemctl restart $SERVICE
    
    if systemctl is-active --quiet $SERVICE; then
        echo "$(date): $SERVICE restarted successfully" >> $LOG_FILE
    else
        echo "$(date): Failed to restart $SERVICE" >> $LOG_FILE
        # Send alert (email, Slack, etc.)
    fi
fi
```

#### Cron Monitoring Setup
```bash
# Add to crontab
*/5 * * * * /opt/hr-analysis/bin/monitor.sh
0 2 * * * /opt/hr-analysis/bin/cleanup.sh  # Daily cleanup
```

## Backup and Recovery

### Data Backup Strategy

#### Automated Backup Script
```bash
#!/bin/bash
# /opt/hr-analysis/bin/backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/opt/hr-analysis/backups"
SOURCE_DIR="/opt/hr-analysis"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup data files
tar -czf $BACKUP_DIR/data_$DATE.tar.gz $SOURCE_DIR/data/

# Backup cache (optional)
tar -czf $BACKUP_DIR/cache_$DATE.tar.gz $SOURCE_DIR/cache/

# Backup configuration
tar -czf $BACKUP_DIR/config_$DATE.tar.gz $SOURCE_DIR/*.env $SOURCE_DIR/*.conf

# Backup reports
tar -czf $BACKUP_DIR/reports_$DATE.tar.gz $SOURCE_DIR/reports/

# Remove backups older than 30 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

#### Database-style Backup (if using external storage)
```bash
# For cloud storage backup
aws s3 sync /opt/hr-analysis/data/ s3://your-bucket/hr-analysis-data/$(date +%Y%m%d)/

# For Azure
az storage blob upload-batch --destination hr-analysis --source /opt/hr-analysis/data/

# For Google Cloud
gsutil -m cp -r /opt/hr-analysis/data/ gs://your-bucket/hr-analysis-data/$(date +%Y%m%d)/
```

### Disaster Recovery Plan

#### Recovery Procedures
```bash
# 1. System Recovery
# Restore system from backup
sudo systemctl stop hr-analysis

# Restore data
cd /opt/hr-analysis
tar -xzf backups/data_YYYYMMDD_HHMMSS.tar.gz

# Restore configuration
tar -xzf backups/config_YYYYMMDD_HHMMSS.tar.gz

# Set permissions
sudo chown -R hr-analysis:hr-analysis data/ cache/ reports/
sudo chmod 755 data/ cache/ reports/

# Start service
sudo systemctl start hr-analysis

# Verify recovery
curl http://localhost:8000/api/health
```

#### Recovery Time Objectives
```yaml
RTO (Recovery Time Objective):
  Data Files: 15 minutes
  Full System: 1 hour
  Configuration: 5 minutes
  
RPO (Recovery Point Objective):
  Critical Data: 1 hour (hourly backups)
  System State: 24 hours (daily backups)
  
Recovery Testing:
  Frequency: Monthly
  Full DR Test: Quarterly
```

## Maintenance Procedures

### Regular Maintenance Tasks

#### Daily Maintenance
```bash
# Check service status
systemctl status hr-analysis

# Check disk usage
df -h /opt/hr-analysis

# Check log file sizes
ls -lh /opt/hr-analysis/logs/

# Review error logs
tail -100 /opt/hr-analysis/logs/application.log | grep ERROR
```

#### Weekly Maintenance
```bash
# Clean up cache files
find /opt/hr-analysis/cache -type f -mtime +7 -delete

# Clean up temporary files
find /tmp -name "hr-analysis-*" -mtime +1 -delete

# Check for updates
pip list --outdated

# System updates (schedule during maintenance window)
sudo apt update && sudo apt upgrade -y
```

#### Monthly Maintenance
```bash
# Full backup verification
./bin/backup.sh
./bin/verify-backup.sh

# Performance review
# Check memory usage trends
# Review response time metrics
# Analyze error patterns

# Security updates
# Update SSL certificates
# Review access logs
# Update firewall rules if needed
```

### Update Procedures

#### Application Updates
```bash
# 1. Backup current version
./bin/backup.sh

# 2. Stop service
sudo systemctl stop hr-analysis

# 3. Update code
git pull origin main
# OR
# tar -xzf hr-analysis-new-version.tar.gz

# 4. Update dependencies
source hr-analysis-env/bin/activate
pip install -r requirements.txt

# 5. Test configuration
python -m src.main --help

# 6. Start service
sudo systemctl start hr-analysis

# 7. Verify update
curl http://localhost:8000/api/health
./run.sh summary  # Test CLI functionality
```

#### Rollback Procedures
```bash
# If update fails, rollback:
sudo systemctl stop hr-analysis

# Restore from backup
tar -xzf backups/data_YYYYMMDD_HHMMSS.tar.gz
tar -xzf backups/config_YYYYMMDD_HHMMSS.tar.gz

# Restore previous code version
git checkout previous-tag
# OR restore from backup

# Install previous dependencies
pip install -r requirements.txt

# Start service
sudo systemctl start hr-analysis

# Verify rollback
curl http://localhost:8000/api/health
```

## Troubleshooting Guide

### Common Issues and Solutions

#### Service Won't Start
```bash
# Check service status
sudo systemctl status hr-analysis

# Check logs for errors
sudo journalctl -u hr-analysis -n 50

# Common causes:
# 1. Port already in use
sudo netstat -tlnp | grep 8000
sudo lsof -i :8000

# 2. Python environment issues
source /opt/hr-analysis/hr-analysis-env/bin/activate
python -c "import fastapi; print('FastAPI available')"

# 3. File permissions
ls -la /opt/hr-analysis/
sudo chown -R hr-analysis:hr-analysis /opt/hr-analysis/

# 4. Missing dependencies
pip install -r requirements.txt
```

#### Data Loading Issues
```bash
# Check data file permissions
ls -la /opt/hr-analysis/data/

# Test data loading manually
cd /opt/hr-analysis
python -c "from src.data.loader import HERPDataLoader; loader = HERPDataLoader(); print('Data loader works')"

# Check for encoding issues
file /opt/hr-analysis/data/*.csv
head -5 /opt/hr-analysis/data/*.csv
```

#### Memory Issues
```bash
# Check memory usage
free -h
ps aux | grep uvicorn | head -5

# Check for memory leaks
# Monitor memory over time
while true; do
    echo "$(date): $(ps aux | grep uvicorn | awk '{sum+=$6} END {print sum/1024 " MB"}')"
    sleep 60
done

# Solutions:
# 1. Reduce worker count
# 2. Add memory limits
# 3. Restart service periodically
```

#### Performance Issues
```bash
# Check CPU usage
top -p $(pgrep -f uvicorn)

# Check I/O wait
iostat -x 1 5

# Check network connections
ss -tuln | grep 8000

# Solutions:
# 1. Scale horizontally (more instances)
# 2. Optimize data processing
# 3. Add caching
# 4. Use SSD storage
```

### Emergency Procedures

#### Service Recovery
```bash
# Emergency restart
sudo systemctl restart hr-analysis

# Force restart if unresponsive
sudo pkill -f uvicorn
sudo systemctl start hr-analysis

# Check for zombie processes
ps aux | grep -E "(uvicorn|python)" | grep -v grep
```

#### Data Recovery
```bash
# If data corruption suspected
# 1. Stop service
sudo systemctl stop hr-analysis

# 2. Backup current state
cp -r /opt/hr-analysis/data /opt/hr-analysis/data.corrupted

# 3. Restore from known good backup
tar -xzf backups/data_YYYYMMDD_HHMMSS.tar.gz

# 4. Restart service
sudo systemctl start hr-analysis
```

#### Security Incident Response
```bash
# If security breach suspected:
# 1. Isolate system
sudo ufw deny in
sudo systemctl stop hr-analysis

# 2. Collect logs
tar -czf incident-logs-$(date +%Y%m%d).tar.gz /opt/hr-analysis/logs/ /var/log/nginx/ /var/log/auth.log

# 3. Review access logs
grep -E "(POST|upload)" /opt/hr-analysis/logs/application.log
grep -E "HTTP/[0-9.]+ (4[0-9][0-9]|5[0-9][0-9])" /var/log/nginx/access.log

# 4. Check for unauthorized files
find /opt/hr-analysis -type f -newer /opt/hr-analysis/KNOWN_GOOD_FILE
```

This completes the comprehensive DEPLOYMENT_SPECIFICATIONS.md document. All deployment scenarios, configurations, and operational procedures are now fully specified for system reconstruction and maintenance.