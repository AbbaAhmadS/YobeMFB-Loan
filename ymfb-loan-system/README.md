# YMFB Loan Application System

A complete full-stack online loan application system for Yobe Microfinance Bank.

## Features

- **User Portal**
  - User registration and authentication (JWT-based)
  - Multi-step loan application with auto-save
  - Account opening application (for external applicants)
  - Secure file uploads (passport photos, NIN, signatures)
  - Application fee payment (₦1,000) via Paystack/Interswitch
  - PDF generation with QR codes
  - Multiple loan applications support

- **Admin Panel**
  - Role-based dashboards:
    - Credit Department
    - Internal Audit
    - Chief Operations Officer
    - Operations Department
    - Managing Director (super admin)
  - Approval/decline/flag workflows
  - Notes and audit trail
  - Search and filtering
  - Reports and analytics

- **Security**
  - Password hashing (bcrypt)
  - JWT authentication
  - Role-based access control (RBAC)
  - Input validation
  - Secure file storage
  - Audit logs

## Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Frontend**: React + TypeScript + Vite
- **Payment**: Paystack & Interswitch integration
- **PDF Generation**: ReportLab + QRCode

## Project Structure

```
ymfb-loan-system/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Core configuration
│   │   ├── models/       # Database models
│   │   ├── schemas/      # Pydantic schemas
│   │   └── services/     # Business logic
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── pages/        # React pages
│   │   ├── components/   # React components
│   │   ├── lib/          # Utilities
│   │   └── store/        # State management
│   └── package.json
├── docker-compose.yml
├── nginx.conf
└── DEPLOYMENT.md
```

## Quick Start

### Development

1. **Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
# Set up .env file
python run.py
```

2. **Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Docker

```bash
docker-compose up -d
```

## Database Schema

Key tables:
- `users` - User accounts with roles
- `loan_applications` - Loan applications
- `account_applications` - Account opening applications
- `guarantors` - Guarantor information (reusable)
- `payments` - Payment records
- `audit_logs` - Audit trail

## API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

## Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed VPS deployment instructions.

## License

Proprietary - Yobe Microfinance Bank

