# Resume Analyzer - Docker Production Deployment

This document provides instructions for deploying the Resume Analyzer application in a production environment using Docker.

## 🚀 Quick Start

### Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)
- OpenAI API key

### Windows Deployment

1. **Clone the repository** (if not already done)
2. **Run the deployment script:**
   ```cmd
   deploy.bat
   ```

### Linux/macOS Deployment

1. **Make the script executable:**
   ```bash
   chmod +x deploy.sh
   ```

2. **Run the deployment script:**
   ```bash
   ./deploy.sh
   ```

## 📋 Manual Deployment

If you prefer manual deployment:

### 1. Environment Setup

Copy the example environment file and configure it:
```bash
cp .env.example .env
```

Edit `.env` and add your configuration:
```env
OPENAI_API_KEY=your-openai-api-key-here
FLASK_SECRET_KEY=your-super-secret-production-key-here
```

### 2. Build and Run

```bash
# Build the Docker image
docker-compose build

# Start the services
docker-compose up -d

# Check if running
curl http://localhost:8000/health
```

## 🐳 Docker Configuration

### Services

- **resume-analyzer**: Main application container
- **redis** (optional): Caching service
- **postgres** (optional): Database service

### Ports

- **8000**: Main application (mapped to host)
- **6379**: Redis (if enabled)
- **5432**: PostgreSQL (if enabled)

### Volumes

- `./uploads:/app/uploads` - Resume upload directory
- `./results:/app/results` - Analysis results storage
- `./logs:/app/logs` - Application logs

## 🔧 Production Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_SECRET_KEY` | Flask session secret | Required |
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `FLASK_ENV` | Flask environment | `production` |
| `WORKERS` | Gunicorn workers | `4` |
| `TIMEOUT` | Request timeout | `120` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Gunicorn Configuration

The application uses Gunicorn as the WSGI server with the following configuration:
- 4 worker processes (configurable)
- 120 second timeout
- Automatic worker recycling
- Health checks enabled

## 📊 Monitoring

### Health Check

The application provides a health check endpoint:
```bash
curl http://localhost:8000/health
```

Response includes:
- System resource usage (CPU, memory, disk)
- Application status
- Configuration validation

### Logs

View application logs:
```bash
# All logs
docker-compose logs

# Follow logs
docker-compose logs -f

# Specific service
docker-compose logs resume-analyzer
```

## 🔧 Management Commands

### Start Services
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### Update Application
```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Scale Workers
```bash
docker-compose up -d --scale resume-analyzer=3
```

## 🔒 Security Considerations

### Production Checklist

- [ ] Use strong `FLASK_SECRET_KEY`
- [ ] Set proper file permissions
- [ ] Enable HTTPS (use reverse proxy like Nginx)
- [ ] Regular security updates
- [ ] Monitor resource usage
- [ ] Backup data regularly
- [ ] Use secrets management for API keys

### Reverse Proxy (Nginx)

For production, use a reverse proxy:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 16M;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 📈 Scaling

### Horizontal Scaling

Scale the application by running multiple containers:
```bash
docker-compose up -d --scale resume-analyzer=3
```

### Load Balancer

Use a load balancer (Nginx, HAProxy, or cloud LB) to distribute traffic across multiple containers.

## 🐛 Troubleshooting

### Common Issues

1. **Container won't start**
   ```bash
   docker-compose logs resume-analyzer
   ```

2. **Permission denied**
   ```bash
   sudo chown -R 1000:1000 uploads results logs
   ```

3. **Out of memory**
   - Reduce worker count
   - Increase container memory limit
   - Check for memory leaks

4. **OpenAI API errors**
   - Verify API key in `.env`
   - Check API quota and billing

### Debug Mode

Run in debug mode for troubleshooting:
```bash
docker-compose -f docker-compose.yml -f docker-compose.debug.yml up
```

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Flask Production Guide](https://flask.palletsprojects.com/en/2.3.x/deploying/)
- [Gunicorn Documentation](https://gunicorn.org/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)

## 🆘 Support

For issues and questions:
1. Check the logs first
2. Review this documentation
3. Check existing GitHub issues
4. Create a new issue with detailed information
