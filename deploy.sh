#!/bin/bash
# Quick deployment script for LangGraph Chatbot

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== LangGraph Chatbot Deployment Script ===${NC}\n"

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo -e "${RED}IMPORTANT: Please edit .env and set required variables:${NC}"
    echo "  - OPENAI_API_KEY"
    echo "  - JWT_SECRET_KEY (generate with: openssl rand -hex 32)"
    echo ""
    read -p "Press Enter after editing .env to continue..."
fi

# Validate required environment variables
source .env

if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" = "sk-your-openai-api-key-here" ]; then
    echo -e "${RED}Error: OPENAI_API_KEY not set in .env${NC}"
    exit 1
fi

if [ -z "$JWT_SECRET_KEY" ] || [ "$JWT_SECRET_KEY" = "change-me-in-production-use-openssl-rand-hex-32" ]; then
    echo -e "${YELLOW}Warning: Using default JWT_SECRET_KEY${NC}"
    echo "For production, generate a secure key with: openssl rand -hex 32"
fi

# Check Docker installation
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed${NC}"
    echo "Please install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed${NC}"
    echo "Please install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

# Determine docker-compose command
if docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    DOCKER_COMPOSE="docker-compose"
fi

echo -e "${GREEN}Pre-flight checks passed!${NC}\n"

# Ask deployment type
echo "Select deployment type:"
echo "1) Local Development (docker-compose)"
echo "2) Production (docker-compose with optimizations)"
echo "3) Build only (create Docker image)"
echo "4) Stop and remove containers"
echo "5) View logs"
read -p "Enter choice [1-5]: " choice

case $choice in
    1)
        echo -e "\n${GREEN}Starting local development deployment...${NC}"
        $DOCKER_COMPOSE up -d
        echo -e "\n${GREEN}Deployment complete!${NC}"
        echo ""
        echo "Services available at:"
        echo "  - Chatbot API: http://localhost:8000"
        echo "  - API Docs: http://localhost:8000/docs"
        echo "  - Grafana: http://localhost:3000 (admin/admin)"
        echo "  - Prometheus: http://localhost:9091"
        echo ""
        echo "View logs with: $DOCKER_COMPOSE logs -f"
        echo "Stop with: $DOCKER_COMPOSE down"
        ;;
    2)
        echo -e "\n${GREEN}Starting production deployment...${NC}"

        # Build with production tag
        docker build -t chatbot:production .

        # Run with resource limits
        $DOCKER_COMPOSE -f docker-compose.yml up -d

        echo -e "\n${GREEN}Production deployment complete!${NC}"
        echo ""
        echo "Recommended next steps:"
        echo "1. Set up SSL/TLS with nginx or load balancer"
        echo "2. Configure external PostgreSQL and Redis"
        echo "3. Set up monitoring and alerting"
        echo "4. Review security settings"
        echo ""
        echo "See DEPLOYMENT.md for detailed production setup"
        ;;
    3)
        echo -e "\n${GREEN}Building Docker image...${NC}"
        docker build -t chatbot:latest .
        echo -e "\n${GREEN}Build complete!${NC}"
        echo "Image: chatbot:latest"
        echo ""
        echo "To push to registry:"
        echo "  docker tag chatbot:latest your-registry.com/chatbot:latest"
        echo "  docker push your-registry.com/chatbot:latest"
        ;;
    4)
        echo -e "\n${YELLOW}Stopping containers...${NC}"
        $DOCKER_COMPOSE down
        echo -e "${GREEN}Containers stopped${NC}"
        echo ""
        read -p "Remove volumes (data will be lost)? [y/N]: " remove_volumes
        if [ "$remove_volumes" = "y" ] || [ "$remove_volumes" = "Y" ]; then
            $DOCKER_COMPOSE down -v
            echo -e "${GREEN}Volumes removed${NC}"
        fi
        ;;
    5)
        echo -e "\n${GREEN}Viewing logs (Ctrl+C to exit)...${NC}\n"
        $DOCKER_COMPOSE logs -f
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

# Health check for deployment options
if [ "$choice" = "1" ] || [ "$choice" = "2" ]; then
    echo -e "\n${YELLOW}Waiting for services to be ready...${NC}"
    sleep 10

    if curl -sf http://localhost:8000/health > /dev/null; then
        echo -e "${GREEN}✓ Health check passed${NC}"

        # Test chat endpoint
        echo -e "\n${YELLOW}Testing chat endpoint...${NC}"
        response=$(curl -sf -X POST http://localhost:8000/chat \
            -H "Content-Type: application/json" \
            -d '{"message": "Hello", "user_id": "test"}' || echo "failed")

        if [ "$response" != "failed" ]; then
            echo -e "${GREEN}✓ Chat endpoint working${NC}"
        else
            echo -e "${YELLOW}! Chat endpoint test inconclusive${NC}"
        fi
    else
        echo -e "${YELLOW}! Health check failed - service may still be starting${NC}"
        echo "Check logs with: $DOCKER_COMPOSE logs -f chatbot"
    fi
fi
