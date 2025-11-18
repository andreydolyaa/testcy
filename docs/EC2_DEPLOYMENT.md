# AWS EC2 Deployment Guide

This guide walks you through deploying the Log Analyzer application on AWS EC2.

## Prerequisites

- AWS account with EC2 access
- SSH key pair for EC2 instance
- Domain name (optional, for production)

## Step 1: Launch EC2 Instance

1. **Instance Type**: t3.medium or larger (recommended for production)
2. **AMI**: Ubuntu 22.04 LTS
3. **Storage**: 20GB+ EBS volume
4. **Security Group Rules**:
   - SSH (22) - Your IP only
   - HTTP (80) - 0.0.0.0/0
   - HTTPS (443) - 0.0.0.0/0 (if using SSL)
   - Custom (8000) - Optional for direct API access

## Step 2: Connect to EC2 Instance

```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

## Step 3: Install Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Install Git
sudo apt install -y git

# Logout and login again for docker group to take effect
exit
```

## Step 4: Clone Repository

```bash
ssh -i your-key.pem ubuntu@your-ec2-ip

git clone https://github.com/yourusername/log-analyzer.git
cd log-analyzer
```

## Step 5: Configure Environment

```bash
# Create .env file for backend
cp backend/.env.example backend/.env

# Edit configuration if needed
nano backend/.env
```

Update the following if needed:
- `MONGODB_URL`: Keep as `mongodb://mongodb:27017` for Docker
- `MAX_FILE_SIZE`: Adjust based on your needs
- `CORS_ORIGINS`: Add your domain

## Step 6: Deploy with Docker Compose

```bash
# Build and start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

## Step 7: Configure Firewall (UFW)

```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

## Step 8: Setup Nginx Reverse Proxy (Optional, if not using Docker nginx)

If you want to use system nginx instead of Docker nginx:

```bash
sudo apt install -y nginx

# Create nginx config
sudo nano /etc/nginx/sites-available/log-analyzer
```

Add this configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 100M;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 600;
        proxy_send_timeout 600;
        proxy_read_timeout 600;
    }
}
```

Enable and restart:

```bash
sudo ln -s /etc/nginx/sites-available/log-analyzer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Step 9: Setup SSL with Let's Encrypt (Production)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## Step 10: Setup Auto-restart on Boot

Create systemd service:

```bash
sudo nano /etc/systemd/system/log-analyzer.service
```

Add:

```ini
[Unit]
Description=Log Analyzer Application
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/ubuntu/log-analyzer
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Enable service:

```bash
sudo systemctl enable log-analyzer
sudo systemctl start log-analyzer
```

## Step 11: Monitoring and Logs

```bash
# View application logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mongodb

# Monitor resource usage
docker stats

# Check disk usage
df -h
```

## Step 12: Backup MongoDB Data

```bash
# Create backup script
nano ~/backup-mongodb.sh
```

Add:

```bash
#!/bin/bash
BACKUP_DIR="/home/ubuntu/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

docker exec log-analyzer-mongodb mongodump --out /tmp/backup
docker cp log-analyzer-mongodb:/tmp/backup $BACKUP_DIR/mongodb_$DATE

# Keep only last 7 days of backups
find $BACKUP_DIR -type d -mtime +7 -exec rm -rf {} +
```

Make executable and add to cron:

```bash
chmod +x ~/backup-mongodb.sh
crontab -e

# Add daily backup at 2 AM
0 2 * * * /home/ubuntu/backup-mongodb.sh
```

## Updating the Application

```bash
cd log-analyzer

# Pull latest changes
git pull

# Rebuild and restart
docker-compose down
docker-compose build
docker-compose up -d
```

## Troubleshooting

### Application not starting

```bash
# Check Docker status
sudo systemctl status docker

# Check logs
docker-compose logs
```

### High memory usage

```bash
# Check resource usage
docker stats

# Restart services
docker-compose restart
```

### Database connection issues

```bash
# Check MongoDB container
docker-compose logs mongodb

# Restart MongoDB
docker-compose restart mongodb
```

## Security Best Practices

1. **Keep system updated**: `sudo apt update && sudo apt upgrade`
2. **Use SSL/TLS**: Setup Let's Encrypt
3. **Restrict SSH access**: Update security group
4. **Regular backups**: Setup automated MongoDB backups
5. **Monitor logs**: Setup CloudWatch or similar
6. **Firewall**: Use UFW or AWS security groups
7. **Environment variables**: Never commit secrets to git

## Performance Optimization

1. **Increase instance size** if handling large logs
2. **Use EBS with high IOPS** for database
3. **Enable CloudWatch monitoring**
4. **Setup auto-scaling** if needed
5. **Use CloudFront CDN** for frontend assets

## Cost Optimization

- Use t3 instances for burstable performance
- Setup auto-shutdown for non-production environments
- Use EBS snapshots instead of continuous backups
- Enable detailed billing alerts

## Support

For issues or questions, refer to the main README.md or create an issue on GitHub.
