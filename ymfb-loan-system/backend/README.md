# YMFB Loan Application System - Backend

## Setup Instructions

1. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
Copy `.env.example` to `.env` and update with your configuration:
```bash
cp .env.example .env
```

4. **Set up PostgreSQL database:**
```sql
CREATE DATABASE ymfb_loan_db;
CREATE USER ymfb_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE ymfb_loan_db TO ymfb_user;
```

5. **Run database migrations (if using Alembic):**
```bash
alembic upgrade head
```

6. **Run the server:**
```bash
python run.py
# Or
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/api/docs`

