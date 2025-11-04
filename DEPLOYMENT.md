# Deployment Guide - Enterprise LangGraph Chatbot

This guide covers multiple deployment options for the enterprise chatbot application.

## Table of Contents
1. [Quick Start (Docker Compose)](#1-quick-start-docker-compose)
2. [Production Docker Deployment](#2-production-docker-deployment)
3. [Kubernetes Deployment](#3-kubernetes-deployment)
4. [Cloud Platform Deployments](#4-cloud-platform-deployments)
5. [Manual/VM Deployment](#5-manualvm-deployment)
6. [Post-Deployment Checklist](#6-post-deployment-checklist)

---

## 1. Quick Start (Docker Compose)

### Prerequisites
- Docker Engine 20.10+
- Docker Compose v2.0+
- OpenAI API key

### Steps

```bash
# 1. Clone and navigate to project
cd /opt/langgraph_x1

# 2. Create environment file
cp .env.example .env

# 3. Edit .env and set required variables
nano .env
# Required: Set OPENAI_API_KEY=sk-...
# Required: Change JWT_SECRET_KEY (generate with: openssl rand -hex 32)

# 4. Start all services
docker-compose up -d

# 5. Verify deployment
curl http://localhost:8000/health

# 6. View logs
docker-compose logs -f chatbot

# 7. Test chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test_user"}'
```

### Accessing Services
- **Chatbot API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Prometheus**: http://localhost:9091
- **Grafana**: http://localhost:3000 (admin/admin)
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### Stopping Services
```bash
docker-compose down              # Stop containers
docker-compose down -v           # Stop and remove volumes (data loss!)
```

---

## 2. Production Docker Deployment

### Production docker-compose.yml

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  chatbot:
    image: your-registry.com/chatbot:latest
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - OPENAI_MODEL=gpt-4o
      - POSTGRES_HOST=${POSTGRES_HOST}
      - POSTGRES_PORT=${POSTGRES_PORT}
      - POSTGRES_DB=${POSTGRES_DB}
      - POSTGRES_USER=${POSTGRES_USER}
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
      - REDIS_HOST=${REDIS_HOST}
      - REDIS_PORT=${REDIS_PORT}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
      - LANGCHAIN_TRACING_V2=true
      - LANGCHAIN_API_KEY=${LANGCHAIN_API_KEY}
      - HITL_ENABLED=true
      - ENABLE_METRICS=true
    volumes:
      - chatbot_data:/app/chroma_db
      - chatbot_logs:/app/logs
    restart: always
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    networks:
      - chatbot-network

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - chatbot
    restart: always
    networks:
      - chatbot-network

volumes:
  chatbot_data:
  chatbot_logs:

networks:
  chatbot-network:
    driver: bridge
```

### Build and Push Image

```bash
# Build production image
docker build -t your-registry.com/chatbot:latest -t your-registry.com/chatbot:v1.0.0 .

# Push to registry
docker push your-registry.com/chatbot:latest
docker push your-registry.com/chatbot:v1.0.0

# Deploy
docker-compose -f docker-compose.prod.yml up -d
```

### NGINX Configuration

Create `nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream chatbot {
        least_conn;
        server chatbot:8000 max_fails=3 fail_timeout=30s;
    }

    server {
        listen 80;
        server_name your-domain.com;

        # Redirect to HTTPS
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_protocols TLSv1.2 TLSv1.3;

        client_max_body_size 10M;

        # API endpoints
        location / {
            proxy_pass http://chatbot;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # WebSocket support
        location /ws/ {
            proxy_pass http://chatbot;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_read_timeout 86400;
        }

        # SSE streaming
        location /chat/stream {
            proxy_pass http://chatbot;
            proxy_set_header Connection '';
            proxy_http_version 1.1;
            chunked_transfer_encoding off;
            proxy_buffering off;
            proxy_cache off;
        }
    }
}
```

---

## 3. Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (1.24+)
- kubectl configured
- Helm 3+ (optional)

### Create Kubernetes Manifests

Create `k8s/` directory with the following files:

#### k8s/namespace.yaml
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: chatbot
```

#### k8s/configmap.yaml
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: chatbot-config
  namespace: chatbot
data:
  OPENAI_MODEL: "gpt-4o"
  POSTGRES_HOST: "postgres-service"
  POSTGRES_PORT: "5432"
  POSTGRES_DB: "chatbot"
  REDIS_HOST: "redis-service"
  REDIS_PORT: "6379"
  HITL_ENABLED: "true"
  ENABLE_METRICS: "true"
```

#### k8s/secrets.yaml
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: chatbot-secrets
  namespace: chatbot
type: Opaque
stringData:
  OPENAI_API_KEY: "sk-your-key-here"
  JWT_SECRET_KEY: "your-jwt-secret-here"
  POSTGRES_USER: "postgres"
  POSTGRES_PASSWORD: "secure-password-here"
  LANGCHAIN_API_KEY: "optional-langsmith-key"
```

#### k8s/postgres-deployment.yaml
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: postgres-pvc
  namespace: chatbot
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres
  namespace: chatbot
spec:
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        ports:
        - containerPort: 5432
        env:
        - name: POSTGRES_DB
          valueFrom:
            configMapKeyRef:
              name: chatbot-config
              key: POSTGRES_DB
        - name: POSTGRES_USER
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: POSTGRES_USER
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: POSTGRES_PASSWORD
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
      volumes:
      - name: postgres-storage
        persistentVolumeClaim:
          claimName: postgres-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: postgres-service
  namespace: chatbot
spec:
  selector:
    app: postgres
  ports:
  - port: 5432
    targetPort: 5432
```

#### k8s/redis-deployment.yaml
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis
  namespace: chatbot
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        ports:
        - containerPort: 6379
---
apiVersion: v1
kind: Service
metadata:
  name: redis-service
  namespace: chatbot
spec:
  selector:
    app: redis
  ports:
  - port: 6379
    targetPort: 6379
```

#### k8s/chatbot-deployment.yaml
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chatbot
  namespace: chatbot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: chatbot
  template:
    metadata:
      labels:
        app: chatbot
    spec:
      containers:
      - name: chatbot
        image: your-registry.com/chatbot:latest
        ports:
        - containerPort: 8000
          name: http
        - containerPort: 9090
          name: metrics
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: OPENAI_API_KEY
        - name: JWT_SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: JWT_SECRET_KEY
        - name: POSTGRES_USER
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: POSTGRES_USER
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: POSTGRES_PASSWORD
        envFrom:
        - configMapRef:
            name: chatbot-config
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: chatbot-service
  namespace: chatbot
spec:
  selector:
    app: chatbot
  ports:
  - name: http
    port: 80
    targetPort: 8000
  - name: metrics
    port: 9090
    targetPort: 9090
  type: LoadBalancer
```

#### k8s/ingress.yaml
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: chatbot-ingress
  namespace: chatbot
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/proxy-body-size: "10m"
    nginx.ingress.kubernetes.io/websocket-services: "chatbot-service"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - chatbot.yourdomain.com
    secretName: chatbot-tls
  rules:
  - host: chatbot.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: chatbot-service
            port:
              number: 80
```

### Deploy to Kubernetes

```bash
# Create namespace
kubectl apply -f k8s/namespace.yaml

# Create secrets (edit first!)
kubectl apply -f k8s/secrets.yaml

# Create config
kubectl apply -f k8s/configmap.yaml

# Deploy databases
kubectl apply -f k8s/postgres-deployment.yaml
kubectl apply -f k8s/redis-deployment.yaml

# Wait for databases
kubectl wait --for=condition=ready pod -l app=postgres -n chatbot --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis -n chatbot --timeout=300s

# Deploy chatbot
kubectl apply -f k8s/chatbot-deployment.yaml

# Setup ingress
kubectl apply -f k8s/ingress.yaml

# Check status
kubectl get pods -n chatbot
kubectl get services -n chatbot

# View logs
kubectl logs -f deployment/chatbot -n chatbot

# Scale deployment
kubectl scale deployment chatbot -n chatbot --replicas=5
```

---

## 4. Cloud Platform Deployments

### AWS (Elastic Container Service)

```bash
# Install AWS CLI and configure
aws configure

# Create ECR repository
aws ecr create-repository --repository-name chatbot

# Build and push
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker build -t <account-id>.dkr.ecr.us-east-1.amazonaws.com/chatbot:latest .
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/chatbot:latest

# Create task definition (see aws/task-definition.json)
aws ecs register-task-definition --cli-input-json file://aws/task-definition.json

# Create service
aws ecs create-service --cluster chatbot-cluster --service-name chatbot --task-definition chatbot --desired-count 3 --launch-type FARGATE
```

### Google Cloud (Cloud Run)

```bash
# Install gcloud CLI and configure
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Build and push
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/chatbot

# Deploy
gcloud run deploy chatbot \
  --image gcr.io/YOUR_PROJECT_ID/chatbot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY=$OPENAI_API_KEY,JWT_SECRET_KEY=$JWT_SECRET_KEY \
  --memory 4Gi \
  --cpu 2 \
  --min-instances 1 \
  --max-instances 10
```

### Azure (Container Instances)

```bash
# Install Azure CLI and login
az login

# Create resource group
az group create --name chatbot-rg --location eastus

# Create container registry
az acr create --resource-group chatbot-rg --name chatbotregistry --sku Basic

# Build and push
az acr build --registry chatbotregistry --image chatbot:latest .

# Deploy
az container create \
  --resource-group chatbot-rg \
  --name chatbot \
  --image chatbotregistry.azurecr.io/chatbot:latest \
  --cpu 2 \
  --memory 4 \
  --registry-login-server chatbotregistry.azurecr.io \
  --registry-username $(az acr credential show --name chatbotregistry --query username -o tsv) \
  --registry-password $(az acr credential show --name chatbotregistry --query passwords[0].value -o tsv) \
  --environment-variables OPENAI_API_KEY=$OPENAI_API_KEY JWT_SECRET_KEY=$JWT_SECRET_KEY \
  --ports 8000 \
  --dns-name-label chatbot-app
```

---

## 5. Manual/VM Deployment

### Prerequisites
- Ubuntu 22.04+ or similar
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Nginx (optional, for reverse proxy)

### Installation Steps

```bash
# 1. Update system
sudo apt update && sudo apt upgrade -y

# 2. Install dependencies
sudo apt install -y python3.11 python3.11-venv python3-pip postgresql-15 redis-server nginx

# 3. Create application user
sudo useradd -m -s /bin/bash chatbot
sudo su - chatbot

# 4. Clone/copy application
cd /home/chatbot
# (Copy your application files here)

# 5. Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# 6. Install Python dependencies
pip install -r requirements.txt

# 7. Configure PostgreSQL
sudo -u postgres psql
CREATE DATABASE chatbot;
CREATE USER chatbot WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE chatbot TO chatbot;
\q

# 8. Create .env file
cp .env.example .env
nano .env
# Set all required variables

# 9. Create systemd service
sudo nano /etc/systemd/system/chatbot.service
```

#### /etc/systemd/system/chatbot.service
```ini
[Unit]
Description=Enterprise Chatbot Service
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=chatbot
WorkingDirectory=/home/chatbot
Environment="PATH=/home/chatbot/venv/bin"
EnvironmentFile=/home/chatbot/.env
ExecStart=/home/chatbot/venv/bin/python -m uvicorn api.server:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# 10. Start service
sudo systemctl daemon-reload
sudo systemctl enable chatbot
sudo systemctl start chatbot
sudo systemctl status chatbot

# 11. Configure Nginx (optional)
sudo nano /etc/nginx/sites-available/chatbot
```

#### /etc/nginx/sites-available/chatbot
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /ws/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# 12. Setup SSL with Let's Encrypt
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## 6. Post-Deployment Checklist

### Security
- [ ] Change default passwords (PostgreSQL, Redis, Grafana)
- [ ] Generate secure JWT_SECRET_KEY: `openssl rand -hex 32`
- [ ] Set up SSL/TLS certificates
- [ ] Configure firewall rules (only expose necessary ports)
- [ ] Enable Redis password authentication
- [ ] Review and set proper CORS settings
- [ ] Set up VPC/network isolation
- [ ] Enable database encryption at rest

### Monitoring
- [ ] Verify Prometheus is collecting metrics: http://your-domain:9091
- [ ] Set up Grafana dashboards
- [ ] Configure alerting rules
- [ ] Enable LangSmith tracing (optional)
- [ ] Set up log aggregation (ELK, Datadog, CloudWatch)
- [ ] Configure health check endpoints

### Performance
- [ ] Test API response times
- [ ] Verify WebSocket connections work
- [ ] Load test with expected traffic
- [ ] Configure auto-scaling rules
- [ ] Set up CDN for static assets (if any)
- [ ] Optimize database connections (connection pooling)

### Backup & Recovery
- [ ] Set up PostgreSQL backups (daily)
- [ ] Configure Redis persistence (AOF/RDB)
- [ ] Backup vector store (ChromaDB directory)
- [ ] Document recovery procedures
- [ ] Test backup restoration

### Testing
```bash
# Health check
curl https://your-domain.com/health

# Chat endpoint
curl -X POST https://your-domain.com/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test"}'

# WebSocket test (using wscat)
npm install -g wscat
wscat -c wss://your-domain.com/ws/test-session

# Metrics
curl https://your-domain.com/metrics

# Load test (using Apache Bench)
ab -n 1000 -c 10 -p payload.json -T application/json https://your-domain.com/chat
```

### Documentation
- [ ] Update API documentation URL
- [ ] Document environment variables
- [ ] Create runbook for common issues
- [ ] Document scaling procedures
- [ ] Create disaster recovery plan

---

## Troubleshooting

### Common Issues

**Issue: Container won't start**
```bash
docker logs chatbot
# Check for missing environment variables or connection errors
```

**Issue: Database connection failed**
```bash
# Check PostgreSQL is running
docker exec -it postgres psql -U postgres
# Verify connection string in .env
```

**Issue: OpenAI API errors**
```bash
# Verify API key is valid
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

**Issue: High memory usage**
```bash
# Monitor container resources
docker stats chatbot
# Consider scaling horizontally or increasing memory limits
```

---

## Scaling Recommendations

### Horizontal Scaling
- Use load balancer (Nginx, AWS ALB, GCP Load Balancer)
- Run 3+ instances for high availability
- Share Redis/PostgreSQL across instances
- Consider managed PostgreSQL (RDS, Cloud SQL)

### Vertical Scaling
- Minimum: 2 CPU, 4GB RAM per instance
- Recommended: 4 CPU, 8GB RAM
- ChromaDB can be memory-intensive with large datasets

### Database Scaling
- PostgreSQL: Use read replicas for checkpointer
- Redis: Use Redis Cluster for distributed caching
- ChromaDB: Consider Pinecone or Weaviate for production scale

---

## Support

For issues or questions:
1. Check logs: `docker-compose logs -f` or `kubectl logs -f deployment/chatbot`
2. Review CLAUDE.md for architecture details
3. Check health endpoint: `/health`
4. Review Prometheus metrics: `/metrics`

## Additional Resources
- LangGraph Documentation: https://langchain-ai.github.io/langgraph/
- FastAPI Documentation: https://fastapi.tiangolo.com/
- Docker Documentation: https://docs.docker.com/
- Kubernetes Documentation: https://kubernetes.io/docs/
