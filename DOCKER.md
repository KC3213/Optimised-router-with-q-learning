# Docker Deployment Guide

## Quick Start

### Build and Run
```bash
docker-compose up --build
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000

### Stop the Application
```bash
docker-compose down
```

### View Logs
```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

## Individual Service Commands

### Build Services
```bash
# Build all
docker-compose build

# Build backend only
docker-compose build backend

# Build frontend only
docker-compose build frontend
```

### Run Services
```bash
# Run in detached mode
docker-compose up -d

# Run specific service
docker-compose up backend
```

### Restart Services
```bash
docker-compose restart
```

### Remove Containers and Volumes
```bash
docker-compose down -v
```

## Troubleshooting

### Port Already in Use
If port 3000 or 5000 is already in use, modify `docker-compose.yml`:
```yaml
ports:
  - "3001:3000"  # Change frontend to port 3001
  - "5001:5000"  # Change backend to port 5001
```

### Check Container Status
```bash
docker-compose ps
```

### Access Container Shell
```bash
# Backend
docker exec -it route-packet-rl-backend sh

# Frontend
docker exec -it route-packet-rl-frontend sh
```

### Rebuild from Scratch
```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

## Production Deployment

For production, consider:
1. Using environment variables for configuration
2. Setting up proper logging
3. Adding health checks
4. Using a reverse proxy (nginx/traefik)
5. Implementing SSL/TLS certificates
