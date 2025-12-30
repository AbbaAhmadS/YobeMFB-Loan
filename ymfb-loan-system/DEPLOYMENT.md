# Deployment Instructions

## Prerequisites

- Linux VPS (Ubuntu 20.04+ recommended)
- PostgreSQL 15+
- Python 3.11+
- Node.js 18+
- Nginx
- SSL certificate (Let's Encrypt recommended)

## Step 1: Server Setup

### Install System Dependencies

```bash
sudo apt update
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx git
sudo apt install -y build-essential libpq-dev
```

### Install Node.js

```bash
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs
```

## Step 2: Database Setup

```bash
sudo -u postgres psql
```

```sql
CREATE DATABASE ymfb_loan_db;
CREATE USER ymfb_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE ymfb_loan_db TO ymfb_user;
\q
```

## Step 3: Backend Deployment

```bash
# Create application directory
sudo mkdir -p /var/www/ymfb-loan
sudo chown $USER:$USER /var/www/ymfb-loan

# Clone or upload your code
cd /var/www/ymfb-loan
# Upload your backend code here

# Create virtual environment
cd backend
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Create uploads directory
mkdir -p uploads

# Create .env file
nano .env
```

Add the following to `.env`:
```
DATABASE_URL=postgresql://ymfb_user:your_secure_password@localhost:5432/ymfb_loan_db
SECRET_KEY=your-very-secure-secret-key-min-32-characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
ENVIRONMENT=production
APPLICATION_FEE=1000
MAX_UPLOAD_SIZE=5242880
UPLOAD_DIR=uploads
PAYSTACK_SECRET_KEY=your-paystack-secret-key
PAYSTACK_PUBLIC_KEY=your-paystack-public-key
INTERSWITCH_MERCHANT_ID=your-interswitch-merchant-id
INTERSWITCH_MERCHANT_KEY=your-interswitch-merchant-key
PAYMENT_GATEWAY=paystack
FRONTEND_URL=https://your-domain.com
CORS_ORIGINS=["https://your-domain.com"]
```

### Initialize Database

```bash
# Run migrations or create tables
python -c "from app.core.database import engine, Base; from app.models import *; Base.metadata.create_all(bind=engine)"
```

### Create Systemd Service

```bash
sudo nano /etc/systemd/system/ymfb-backend.service
```

Add:
```ini
[Unit]
Description=YMFB Loan Backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/ymfb-loan/backend
Environment="PATH=/var/www/ymfb-loan/backend/venv/bin"
ExecStart=/var/www/ymfb-loan/backend/venv/bin/gunicorn -c gunicorn_config.py app.main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable ymfb-backend
sudo systemctl start ymfb-backend
```

## Step 4: Frontend Deployment

```bash
cd /var/www/ymfb-loan/frontend

# Install dependencies
npm install

# Build for production
npm run build

# The dist folder will contain the built files
```

## Step 5: Nginx Configuration

```bash
sudo nano /etc/nginx/sites-available/ymfb-loan
```

Copy the nginx.conf content and update the domain name.

```bash
sudo ln -s /etc/nginx/sites-available/ymfb-loan /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## Step 6: SSL Certificate (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## Step 7: Firewall Configuration

```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

## Monitoring

```bash
# Check backend service
sudo systemctl status ymfb-backend

# Check logs
sudo journalctl -u ymfb-backend -f

# Check nginx
sudo systemctl status nginx
sudo tail -f /var/log/nginx/error.log
```

## Backup

Set up regular database backups:

```bash
# Create backup script
sudo nano /usr/local/bin/ymfb-backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/ymfb-loan"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR
sudo -u postgres pg_dump ymfb_loan_db > $BACKUP_DIR/db_$DATE.sql
find $BACKUP_DIR -name "db_*.sql" -mtime +7 -delete
```

```bash
sudo chmod +x /usr/local/bin/ymfb-backup.sh

# Add to crontab
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/ymfb-backup.sh
```

