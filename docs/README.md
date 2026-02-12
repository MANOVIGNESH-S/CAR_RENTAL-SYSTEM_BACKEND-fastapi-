# Car Rental System API

A comprehensive **RESTful API backend** built with **FastAPI** for managing car rentals, real-time GPS tracking, payments, bookings, and customer notifications with WebSocket support.

---

## **Features**

### **User Management**
- Role-based access control (Admin, Staff, User)
- JWT-based authentication & refresh tokens
- Secure password hashing with Argon2
- User profiles & preferences management
- Document verification (License, Aadhaar, PAN)
- Support for additional driver licenses

### **Vehicle Management**
- Complete vehicle CRUD operations
- Vehicle specifications & features tracking
- Customer testimonials & reviews
- Real-time availability status
- Maintenance scheduling & tracking
- Filter options by category, fuel type, transmission

### **Booking System**
- Flexible hourly & daily booking rates
- Intelligent conflict detection
- Booking extensions & rescheduling
- Vehicle change requests
- Cancellation with automated refund calculation
- Pickup/return status tracking
- Overdue booking detection with late fee calculation

### **Payment Processing**
- Multiple payment gateway support (Razorpay, Paytm, PhonePe)
- Secure payment confirmation callbacks
- Automated refund processing
- Payment statistics & financial analytics
- Transaction history tracking

### **GPS Tracking & Monitoring**
- Real-time vehicle location updates
- Complete trip history & route tracking
- Location-based analytics & reporting
- Automated GPS data polling service
- Trip summary generation

### **Loyalty & Rewards**
- Points-based loyalty system
- Multi-tier membership (Bronze, Silver, Gold, Platinum)
- Referral program with bonus rewards
- Points redemption for discounts
- Membership benefits tracking

### **Real-time Notifications**
- WebSocket-based instant notifications
- Email notifications via SMTP (Gmail)
- SMS notifications via Twilio
- Configurable notification preferences
- Beautiful HTML email templates (Jinja2)
- Notification history & read status

### **Offers & Promotions**
- Discount code management
- Percentage & fixed amount discounts
- User-specific & global offers
- Offer usage tracking & analytics
- Automatic discount validation

### **Support System**
- Ticket-based customer support
- Priority-based ticket assignment
- Multi-level ticket status tracking
- Support response history
- Admin ticket management

### **Backup & Restore**
- Automated database backups to GitHub
- Scheduled backup jobs
- Point-in-time restore capability
- Backup history tracking

---

## **Technology Stack**

| Component          | Technology              | Version   |
|--------------------|-------------------------|-----------|
| Framework          | FastAPI                 | 0.104+    |
| Language           | Python                  | 3.11+     |
| SQL Database       | PostgreSQL              | 15+       |
| NoSQL Database     | MongoDB                 | 7.0+      |
| ORM                | SQLAlchemy              | 2.0+      |
| Migrations         | Alembic                 | 1.12+     |
| Validation         | Pydantic                | 2.0+      |
| Authentication     | JWT (python-jose)       | 3.3+      |
| Password Hashing   | Argon2                  | 23.1+     |
| ASGI Server        | Uvicorn                 | 0.24+     |
| WebSocket          | FastAPI WebSockets      | Built-in  |
| Email Templates    | Jinja2                  | 3.1+      |
| Email Service      | SMTP (smtplib)          | Built-in  |
| SMS Service        | Twilio                  | 8.0+      |
| RPC Framework      | gRPC                    | 1.59+     |
| Backup Storage     | GitHub API              | REST v3   |

---

## **Prerequisites**

Ensure you have the following installed:

- **Python 3.11+**
- **PostgreSQL 15+**
- **MongoDB 7.0+** (or MongoDB Atlas account)
- **pip** (latest version)
- **Git**
- **Gmail Account** (for SMTP email notifications)
- **Twilio Account** (optional, for SMS notifications)
- **GitHub Account** (for automated backups)

---

## **Installation**

### **1️⃣ Clone the Repository**

git clone https://github.com/MANOVIGNESH-S/car-rental-backend.git
cd car-rental-backend

2️⃣ Create a Virtual Environment

python -m venv venv

# Activate virtual environment

venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

3️⃣ Install Dependencies

pip install --upgrade pip
pip install -r requirements.txt

Optional development dependencies:

pip install pytest pytest-cov black flake8 mypy

Configuration

Create .env File

cp .env.example .env

Edit .env with your configuration:

# Application Settings
APP_NAME=Car Rental System API
VERSION=1.0.0
DEBUG=true

# PostgreSQL Database
POSTGRES_HOST=localhost
POSTGRES_DB=car_rental_system
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_postgres_password

# MongoDB Database
MONGO_USER=your_mongo_username
MONGO_PASSWORD=your_mongo_password
MONGO_CLUSTER=cluster0.xxxxx.mongodb.net
MONGO_DB=car_rental_system

# Security & JWT
SECRET_KEY=your-super-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
REFRESH_TOKEN_EXPIRE_DAYS=7

# GitHub Backup Integration
GITHUB_BACKUP_TOKEN=ghp_your_github_personal_access_token
GITHUB_BACKUP_REPO=car-rental-backups
GITHUB_BACKUP_OWNER=your_github_username

# Email Configuration (SMTP - Gmail)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-gmail-app-password
SMTP_FROM=noreply@carrental.com

# SMS Configuration (Twilio)
SMS_PROVIDER=twilio
SMS_ACCOUNT_SID=your_twilio_account_sid
SMS_AUTH_TOKEN=your_twilio_auth_token
SMS_FROM=+1234567890

# Notification Toggles
NOTIFICATION_WEBSOCKET_ENABLED=true
NOTIFICATION_EMAIL_ENABLED=false
NOTIFICATION_SMS_ENABLED=false

# Frontend Application URL

FRONTEND_URL=http://localhost:4200

Generate Secret Key

python -c "import secrets; print(secrets.token_urlsafe(32))"

Copy the output and paste it as SECRET_KEY in .env

Database Setup

1️⃣ PostgreSQL Setup

# Login to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE car_rental_system;

# Exit psql
\q

2️⃣ MongoDB Setup

Option A: MongoDB Atlas (Recommended)

Sign up at MongoDB Atlas

Create a new cluster
Get connection string
Add your IP to whitelist
Update MONGO_USER, MONGO_PASSWORD, MONGO_CLUSTER in .env

Option B: Local MongoDB

# Install MongoDB locally
# Update .env with local connection string
MONGO_URL=mongodb://localhost:27017/car_rental_system

3️⃣ Run Database Migrations

# Generate initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head

4️⃣ Seed Initial Data (Optional)

python scripts/seed_data.py

Running the Application

Development Mode

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Access the application at:

API Base URL: http://localhost:8000
Swagger UI (Interactive Docs): http://localhost:8000/api/docs
ReDoc (Alternative Docs): http://localhost:8000/redoc
Production Mode

uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
With Gunicorn (Production)

gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

Docker Support

# Build Docker image
docker build -t car-rental-api .

# Run container
docker run -d -p 8000:8000 --env-file .env car-rental-api

Using Docker Compose:

docker-compose up -d

API Documentation

Once the application is running, access comprehensive interactive documentation:

Swagger UI → http://localhost:8000/api/docs
ReDoc → http://localhost:8000/api/redoc
OpenAPI JSON Schema → http://localhost:8000/openapi.json
Base URL:

Code
Development: http://localhost:8000
Production: https://api.yourdomain.com
Project Structure
Code
car-rental-backend/
│
├── app/
│   ├── api/
│   │   └── routers/              # API endpoint routers
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       ├── vehicles.py
│   │       ├── bookings.py
│   │       ├── payments.py
│   │       ├── users.py
│   │       ├── documents.py
│   │       ├── loyalty.py
│   │       ├── offers.py
│   │       ├── reviews.py
│   │       ├── support.py
│   │       ├── gps.py
│   │       ├── notifications.py
│   │       ├── backups.py
│   │       └── settings.py
│   │
│   ├── core/                     # Core configuration
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── security.py
│   │   └── gps_poller.py
│   │
│   ├── grpc/                     # gRPC services
│   │   ├── generated/
│   │   └── services/
│   │
│   ├── middleware/               # Custom middleware
│   │   └── __init__.py
│   │
│   ├── models/                   # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── users.py
│   │   ├── vehicles.py
│   │   ├── bookings.py
│   │   ├── payments.py
│   │   ├── documents.py
│   │   ├── loyalty.py
│   │   ├── offers.py
│   │   ├── reviews.py
│   │   ├── support.py
│   │   └── mongo.py
│   │
│   ├── schemas/                  # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── users.py
│   │   ├── vehicles.py
│   │   ├── bookings.py
│   │   ├── payments.py
│   │   ├── documents.py
│   │   ├── loyalty.py
│   │   ├── offers.py
│   │   ├── reviews.py
│   │   ├── support.py
│   │   ├── gps.py
│   │   └── notifications.py
│   │
│   ├── services/                 # Business logic
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── vehicle_service.py
│   │   ├── booking_service.py
│   │   ├── payment_service.py
│   │   ├── user_service.py
│   │   ├── notification_service.py
│   │   ├── email_service.py
│   │   └── sms_service.py
│   │
│   ├── templates/                # Email templates
│   │   └── notification.html
│   │
│   ├── utils/                    # Utilities
│   │   └── __init__.py
│   │
│   ├── websocket/                # WebSocket
│   │   ├── __init__.py
│   │   ├── manager.py
│   │   └── router.py
│   │
│   └── main.py                   # Entry point
│
├── alembic/                      # Migrations
├── backups/                      # Backups
├── docs/                         # Documentation
├── scripts/                      # Scripts
├── tests/                        # Tests
├── venv/                         # Virtual env
│
├── .env                          # Environment
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── README.md
├── requirements.txt
└── test_websocket.html

API Endpoints Overview


## API Endpoints Overview

This section lists all available API endpoints categorized by functionality.

---

### Authentication (7 endpoints)

| Method | Endpoint                      | Description              | Auth Required |
|--------|--------------------------------|---------------------------|---------------|
| POST   | /auth/login                    | User login                | No            |
| POST   | /auth/register                 | User registration         | No            |
| POST   | /auth/refresh                  | Refresh access token      | Yes           |
| POST   | /auth/logout                   | User logout               | Yes           |
| GET    | /auth/me                       | Get current user          | Yes           |
| POST   | /auth/admin/login              | Admin login               | No            |
| POST   | /auth/forgot-password          | Password reset request    | No            |

---

### User Management (10 endpoints)

| Method | Endpoint                                   | Description            | Auth Required |
|--------|---------------------------------------------|-------------------------|---------------|
| GET    | /users/                                    | List all users          | Admin         |
| GET    | /users/me                                  | Get my profile          | Yes           |
| GET    | /users/{user_id}                           | Get user by ID          | Admin         |
| PUT    | /users/{user_id}                           | Update user             | Admin/Self    |
| DELETE | /users/{user_id}                           | Deactivate user         | Admin         |
| POST   | /users/{user_id}/profile                   | Create profile          | Yes           |
| GET    | /users/{user_id}/profile                   | Get profile             | Yes           |
| PUT    | /users/{user_id}/profile                   | Update profile          | Yes           |
| POST   | /users/{user_id}/preferences               | Create preferences      | Yes           |
| GET    | /users/{user_id}/preferences               | Get preferences         | Yes           |

---

### Vehicle Management (16 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /vehicles/                                             | Create vehicle               | Admin         |
| GET    | /vehicles/                                             | List vehicles                | No            |
| GET    | /vehicles/filter-options                               | Get filter options           | No            |
| GET    | /vehicles/{vehicle_id}                                 | Get vehicle details          | No            |
| PUT    | /vehicles/{vehicle_id}                                 | Update vehicle               | Admin         |
| DELETE | /vehicles/{vehicle_id}                                 | Delete vehicle               | Admin         |
| POST   | /vehicles/specifications                               | Create specifications        | Admin         |
| PUT    | /vehicles/{vehicle_id}/specifications                  | Update specifications        | Admin         |
| POST   | /vehicles/features                                     | Create features              | Admin         |
| PUT    | /vehicles/{vehicle_id}/features                        | Update features              | Admin         |
| GET    | /vehicles/testimonials                                 | Get all testimonials         | No            |
| POST   | /vehicles/testimonials                                 | Create testimonial           | Yes           |
| GET    | /vehicles/{vehicle_id}/testimonials                    | Get vehicle testimonials     | No            |
| GET    | /vehicles/testimonials/{testimonial_id}                | Get testimonial              | No            |
| PUT    | /vehicles/testimonials/{testimonial_id}                | Update testimonial           | Admin         |
| DELETE | /vehicles/testimonials/{testimonial_id}                | Delete testimonial           | Admin         |


### Booking Management (20 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /bookings/                                             | Create booking               | Yes           |
| GET    | /bookings/                                             | List bookings                | Admin         |
| GET    | /bookings/my-bookings                                  | Get my bookings              | Yes           |
| GET    | /bookings/{booking_id}                                 | Get booking details          | Yes/Admin     |
| PUT    | /bookings/{booking_id}                                 | Update booking               | Yes/Admin     |
| DELETE | /bookings/{booking_id}                                 | Cancel booking               | Yes/Admin     |
| PATCH  | /bookings/{booking_id}/pickup                          | Mark pickup                  | Admin         |
| PATCH  | /bookings/{booking_id}/return                          | Mark return                  | Admin         |
| GET    | /bookings/admin/overdue                                | Get overdue bookings         | Admin         |
| GET    | /bookings/{booking_id}/late-fee                        | Calculate late fee           | Admin         |
| POST   | /bookings/extend                                       | Extend booking               | Yes           |
| POST   | /bookings/reschedule                                   | Reschedule booking           | Yes           |
| POST   | /bookings/car-change                                   | Change vehicle               | Yes/Admin     |
| POST   | /bookings/cancel                                       | Cancel with fee              | Yes           |
| GET    | /bookings/{booking_id}/history                         | Get booking history          | Yes/Admin     |
| PATCH  | /bookings/{booking_id}/status                          | Update status                | Admin         |
| PATCH  | /bookings/{booking_id}/payment-status                  | Update payment status        | Admin         |
| GET    | /bookings/vehicle/{vehicle_id}/bookings                | Get vehicle bookings         | Admin         |
| GET    | /bookings/user/{user_id}/bookings                      | Get user bookings            | Admin         |

---

### Payment Processing (12 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /payments/                                             | Create payment               | Yes           |
| GET    | /payments/                                             | List payments                | Admin         |
| GET    | /payments/my-payments                                  | Get my payments              | Yes           |
| GET    | /payments/{payment_id}                                 | Get payment details          | Yes/Admin     |
| PUT    | /payments/{payment_id}                                 | Update payment               | Admin         |
| GET    | /payments/booking/{booking_id}/payment                 | Get booking payment          | Yes/Admin     |
| POST   | /payments/confirm                                      | Confirm payment              | No (Webhook)  |
| POST   | /payments/fail                                         | Mark payment failed          | No (Webhook)  |
| POST   | /payments/{payment_id}/refund                          | Process refund               | Admin         |
| PATCH  | /payments/{payment_id}/status                          | Update status                | Admin         |
| GET    | /payments/statistics/overview                          | Payment statistics           | Admin         |
| GET    | /payments/user/{user_id}/payments                      | Get user payments            | Admin         |

---

### Loyalty & Rewards (14 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /loyalty/accounts                                      | Create loyalty account       | Yes           |
| GET    | /loyalty/accounts/me                                   | Get my account               | Yes           |
| GET    | /loyalty/accounts/{user_id}                            | Get loyalty account          | Admin         |
| GET    | /loyalty/accounts/code/{code}                          | Get by referral code         | No            |
| GET    | /loyalty/accounts/me/benefits                          | Get membership benefits      | Yes           |
| POST   | /loyalty/points/add                                    | Add points                   | Admin         |
| POST   | /loyalty/points/redeem                                 | Redeem points                | Yes           |
| GET    | /loyalty/points/history                                | Get points history           | Yes           |
| GET    | /loyalty/points/history/{user_id}                      | Get user points history      | Admin         |
| POST   | /loyalty/referrals                                     | Create referral              | Yes           |
| GET    | /loyalty/referrals/me                                  | Get my referrals             | Yes           |
| GET    | /loyalty/referrals/{user_id}                           | Get user referrals           | Admin         |
| PATCH  | /loyalty/referrals/complete-signup                     | Complete signup              | No (System)   |
| GET    | /loyalty/statistics/overview                           | Loyalty statistics           | Admin         |

---

### Offers & Promotions (14 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /offers/                                               | Create offer                 | Admin         |
| GET    | /offers/                                               | List offers                  | No            |
| GET    | /offers/active                                         | Get active offers            | No            |
| GET    | /offers/{offer_id}                                    | Get offer details            | No            |
| PUT    | /offers/{offer_id}                                    | Update offer                 | Admin         |
| DELETE | /offers/{offer_id}                                    | Delete offer                 | Admin         |
| GET    | /offers/code/{code}                                   | Get by code                  | No            |
| PATCH  | /offers/{offer_id}/toggle                             | Toggle status                | Admin         |
| POST   | /offers/validate                                       | Validate offer               | Yes           |
| POST   | /offers/apply                                          | Apply offer                  | Yes           |
| GET    | /offers/usage/me                                       | My offer usage               | Yes           |
| GET    | /offers/usage/user/{user_id}                           | User offer usage             | Admin         |
| GET    | /offers/{offer_id}/stats                               | Offer statistics             | Admin         |
| GET    | /offers/statistics/overview                            | Offers overview              | Admin         |


### GPS Tracking (10 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /gps/vehicles/{vehicle_id}/location                    | Update location              | System        |
| GET    | /gps/vehicles/{vehicle_id}/location                    | Get current location         | Admin         |
| GET    | /gps/vehicles/locations                                | Get all locations            | Admin         |
| GET    | /gps/bookings/{booking_id}/location-history            | Booking trip history         | Yes/Admin     |
| GET    | /gps/vehicles/{vehicle_id}/location-history            | Vehicle history              | Admin         |
| POST   | /gps/sync/gps-data                                     | Sync GPS data                | System        |
| GET    | /gps/sync/gps-data/status                              | Sync status                  | Admin         |
| GET    | /gps/poller/status                                     | Poller status                | Admin         |
| POST   | /gps/poller/interval/{seconds}                         | Set poll interval            | Admin         |
| GET    | /gps/bookings/{booking_id}/trip-summary                | Trip summary                 | Yes/Admin     |

---

### Notifications (7 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| GET    | /notifications/my-notifications                        | Get my notifications         | Yes           |
| GET    | /notifications/unread-count                            | Unread count                 | Yes           |
| PATCH  | /notifications/{notification_id}/read                  | Mark as read                 | Yes           |
| POST   | /notifications/mark-all-read                           | Mark all as read             | Yes           |
| DELETE | /notifications/{notification_id}                       | Delete notification          | Yes           |
| POST   | /notifications/broadcast                               | Broadcast notification       | Admin         |
| POST   | /notifications/send                                    | Send to user                 | Admin         |

---

### Reviews (11 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /reviews/                                              | Create review                | Yes           |
| GET    | /reviews/vehicle/{vehicle_id}                          | Get vehicle reviews          | No            |
| GET    | /reviews/my-reviews                                    | Get my reviews               | Yes           |
| GET    | /reviews/{review_id}                                   | Get review                   | No            |
| PUT    | /reviews/{review_id}                                   | Update review                | Yes           |
| DELETE | /reviews/{review_id}                                   | Delete review                | Yes/Admin     |
| PATCH  | /reviews/{review_id}/helpful                           | Mark review as helpful       | Yes           |
| GET    | /reviews/admin/pending                                 | Get pending reviews          | Admin         |
| PATCH  | /reviews/{review_id}/approve                           | Approve review               | Admin         |
| PATCH  | /reviews/{review_id}/hide                              | Hide review                  | Admin         |
| POST   | /reviews/{review_id}/admin-response                    | Admin response to review     | Admin         |

---

### Support Tickets (9 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /support/tickets                                       | Create ticket                | Yes           |
| GET    | /support/tickets                                       | List all tickets             | Admin         |
| GET    | /support/tickets/my                                   | Get my tickets               | Yes           |
| GET    | /support/tickets/{ticket_id}                           | Get ticket                   | Yes/Admin     |
| PUT    | /support/tickets/{ticket_id}                           | Update ticket                | Admin         |
| PATCH  | /support/tickets/{ticket_id}/assign                    | Assign ticket                | Admin         |
| PATCH  | /support/tickets/{ticket_id}/close                     | Close ticket                 | Admin         |
| POST   | /support/responses                                    | Add response                 | Admin         |
| GET    | /support/tickets/{ticket_id}/responses                 | Get responses                | Yes/Admin     |

---

### Backup & Restore (6 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /backups/                                              | Create backup                | Admin         |
| GET    | /backups/                                              | List backups                 | Admin         |
| GET    | /backups/{backup_id}                                   | Get backup details           | Admin         |
| DELETE | /backups/{backup_id}                                   | Delete backup                | Admin         |
| POST   | /backups/restore                                       | Restore backup               | Admin         |
| GET    | /backups/restores/history                              | Get restore history          | Admin         |

---

### Document Management (13 endpoints)

| Method | Endpoint                                               | Description                 | Auth Required |
|--------|---------------------------------------------------------|------------------------------|---------------|
| POST   | /documents/{user_id}/documents                         | Upload documents             | Yes           |
| GET    | /documents/{user_id}/documents                         | Get documents                | Yes/Admin     |
| PUT    | /documents/{user_id}/documents                         | Update documents             | Yes           |
| PATCH  | /documents/{user_id}/documents/verify/{type}            | Verify document              | Admin         |
| GET    | /documents/{user_id}/documents/status                   | Get verification status      | Yes           |
| POST   | /documents/{user_id}/additional-licenses                | Add additional license       | Yes           |
| GET    | /documents/{user_id}/additional-licenses                | Get licenses                 | Yes           |
| GET    | /documents/additional-licenses/{license_id}             | Get license by ID            | Yes           |
| PUT    | /documents/additional-licenses/{license_id}             | Update license               | Yes           |
| DELETE | /documents/additional-licenses/{license_id}             | Delete license               | Yes           |
| PATCH  | /documents/additional-licenses/{license_id}/verify      | Verify license               | Admin         |
| PATCH  | /documents/additional-licenses/{license_id}/unverify    | Unverify license             | Admin         |

---

### Company Settings (2 endpoints)

| Method | Endpoint           | Description      | Auth Required |
|--------|--------------------|------------------|---------------|
| GET    | /settings/         | Get settings     | Admin         |
| PUT    | /settings/         | Update settings  | Admin         |

---

### Health Check (2 endpoints)

| Method | Endpoint  | Description     | Auth Required |
|--------|------------|----------------|---------------|
| GET    | /          | Root endpoint  | No            |
| GET    | /health    | Health status  | No            |

---

**Total API Endpoints:** 163

## Authentication & Authorization

### JWT Token System

The API uses **JSON Web Tokens (JWT)** for stateless authentication:

- **Access Token:** 24 hours (1440 minutes)
- **Refresh Token:** 7 days

### Getting a JWT Token

#### User Login

```bash

POST /auth/login

Body (form-data):
{
  "username": "9876543210", 
  "password": "your_password"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

#### Admin Login

```bash
POST /auth/admin/login

Body (form-data):
{
  "username": "admin@gmail.com",
  "password": "admin_password"
}
```

### Using the Token

Include the access token in the **Authorization header**:

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Refreshing Tokens

```bash
POST /auth/refresh

Headers:
Authorization: Bearer <refresh_token>

Response:
{
  "access_token": "new_access_token...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

### Role-Based Access Control (RBAC)

| Role | Permissions |
|------|-------------|
| **Admin** | Full system access, manage users, vehicles, bookings, payments |
| **Staff** | Manage bookings, vehicles, view reports |
| **User** | Create bookings, make payments, view own data |

---

## WebSocket Notifications

### Real-time Notification System

The API provides **WebSocket support** for instant push notifications.

### Connecting to WebSocket

#### JavaScript Example

```javascript

const token = "your_jwt_access_token";
const ws = new WebSocket(`ws://localhost:8000/ws/notifications?token=${token}`);

ws.onopen = () => {
  console.log('Connected to notification service');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Notification received:', data);
  
  // Display notification to user
  if (data.type === 'notification') {
    alert(`${data.data.title}: ${data.data.message}`);
  }
};

ws.onclose = () => {
  console.log('Disconnected from notification service');
};
```

### Testing WebSocket

Open `test_websocket.html` in your browser:

1. Paste your JWT token
2. Click **"Connect"**
3. Trigger actions (payment confirmation, booking)
4. See real-time notifications appear

### Notification Types

| Type | Description |
|------|-------------|
| `payment_success` | Payment confirmed |
| `payment_failed` | Payment failed |
| `booking_confirmed` | Booking confirmed |
| `booking_cancelled` | Booking cancelled |
| `trip_reminder` | Trip starting soon |
| `broadcast` | Admin announcements |

---

## Email Notification Setup

### Gmail SMTP Configuration

#### 1️⃣ Enable 2-Step Verification

- Go to [Google Account Security](https://myaccount.google.com/security)
- Enable **2-Step Verification**

#### 2️⃣ Generate App Password

- Go to [App Passwords](https://myaccount.google.com/apppasswords)
- Select **Mail** as app
- Copy the **16-character password**

#### 3️⃣ Update `.env`

```env
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=xxxx-xxxx-xxxx-xxxx  # App password
NOTIFICATION_EMAIL_ENABLED=true
```

### Email Templates

Email notifications use **Jinja2 templates** located in `app/templates/notification.html`.

The template dynamically adjusts based on notification type:

- 🟢 **Green badge** for `payment_success`
- 🔴 **Red badge** for `payment_failed`
- 🔵 **Blue badge** for `booking_confirmed`
- 🟡 **Yellow badge** for `booking_cancelled`

---

## SMS Notification Setup

### Twilio Configuration

#### 1️⃣ Sign up

Visit [Twilio Console](https://www.twilio.com/console)

#### 2️⃣ Get credentials

- **Account SID**
- **Auth Token**
- **Phone Number**

#### 3️⃣ Update `.env`

```env
SMS_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
SMS_AUTH_TOKEN=your_auth_token_here
SMS_FROM=+1234567890
NOTIFICATION_SMS_ENABLED=true
```

### SMS Providers Supported

- **Twilio** (default)
- **AWS SNS** (configurable)
- **MSG91** (configurable)

---

## Testing

### Manual Testing

Use **Swagger UI** at [http://localhost:8000/docs](http://localhost:8000/docs) for interactive API testing.

### Complete Test Flow

#### 1. User Registration

```bash
POST /auth/register
{
  "email": "test@example.com",
  "phone": "9876543210",
  "password": "Test@123",
  "fullName": "Test User"
}
```

#### 2. User Login

```bash
POST /auth/login
{
  "username": "9876543210",
  "password": "Test@123"
}
```

#### 3. Browse Vehicles

```bash
GET /vehicles/?page=1&page_size=10
```

#### 4. Create Booking

```bash
POST /bookings/
{
  "vehicleId": 3,
  "userId": 1,
  "startDate": "2025-11-05",
  "endDate": "2025-11-08",
  "totalAmount": 7670.00
}
```

#### 5. Create Payment

```bash
POST /payments/
{
  "bookingId": "BK20251101120000001",
  "userId": 1,
  "amount": 7670.00,
  "paymentMethod": "upi"
}
```

#### 6. Confirm Payment (Webhook)

```bash
POST /payments/confirm
{
  "paymentId": "PAY202511011200001A2B3C",
  "transactionId": "TXN_RAZORPAY_123456"
}
```

#### 7. Check Notifications

- **WebSocket:** See real-time notification in `test_websocket.html`
- **Email:** Check inbox for payment confirmation email
- **REST API:** `GET /notifications/my-notifications`

### Automated Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Open coverage report
open htmlcov/index.html
```

---

## Troubleshooting

### Database Connection Issues

**Error:** `could not connect to server: Connection refused`

**Solution:**

```bash
# Check PostgreSQL status
sudo service postgresql status

# Start PostgreSQL
sudo service postgresql start

# Verify connection
psql -U postgres -h localhost

# Check .env DATABASE_URL is correct
```

### MongoDB Connection Issues

**Error:** `ServerSelectionTimeoutError: [Errno 11001] getaddrinfo failed`

**Solution:**

- Check internet connection
- Verify MongoDB Atlas cluster is running
- Whitelist your IP in MongoDB Atlas Network Access
- Check `MONGO_USER`, `MONGO_PASSWORD`, `MONGO_CLUSTER` in `.env`

### Email Not Sending

**Error:** No emails received

**Solution:**

```bash
# Check server console for errors
# Common errors:

# 1. SMTP credentials wrong
# - Verify SMTP_USER and SMTP_PASSWORD in .env
# - Use Gmail App Password, NOT regular password

# 2. Email not enabled
NOTIFICATION_EMAIL_ENABLED=true  # in .env

# 3. Check spam folder

# 4. Test SMTP connection
telnet smtp.gmail.com 587
```

### WebSocket Connection Failed

**Error:** `WebSocket connection to 'ws://localhost:8000/ws/notifications' failed`

**Solution:**

```bash
# 1. Install WebSocket support
pip install 'uvicorn[standard]'

# 2. Restart server
uvicorn app.main:app --reload

# 3. Verify token is valid
GET /auth/me
Headers: Authorization: Bearer YOUR_TOKEN

# 4. Check token hasn't expired (24 hours)
```

### Port Already in Use

**Error:** `[Errno 48] Address already in use`

**Solution:**

```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill the process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Or run on different port
uvicorn app.main:app --port 8001
```

### Migration Errors

**Error:** `Target database is not up to date`

**Solution:**

```bash
# Check current migration
alembic current

# View migration history
alembic history

# Apply pending migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Reset migrations (CAUTION: Data loss)
alembic downgrade base
alembic upgrade head
```

### Import/Module Errors

**Error:** `ModuleNotFoundError: No module named 'app'`

**Solution:**

```bash
# 1. Ensure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# 2. Reinstall dependencies
pip install -r requirements.txt

# 3. Check PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"  # macOS/Linux
set PYTHONPATH=%PYTHONPATH%;%CD%  # Windows
```

### JWT Token Issues

**Error:** `Could not validate credentials`

**Solution:**

- Verify `SECRET_KEY` in `.env` matches server
- Check token hasn't expired (24 hours for access token)
- Ensure `Authorization: Bearer <token>` header format
- Verify token is for correct user/admin account type

### Payment Gateway Webhook Errors

**Error:** `403 Forbidden on /payments/confirm`

**Solution:**

- Webhook endpoints don't require authentication
- Verify payment gateway IP is whitelisted
- Check webhook signature validation (if implemented)
- Test with Postman/cURL first

---


## Performance Optimization

### Database Indexing

Key indexes are automatically created:

- User email & phone (unique)
- Booking dates & status
- Payment status & date
- GPS location (geospatial)
- Notification user_id & created_at

### Query Optimization

- Use `select_related()` for foreign keys
- Use `prefetch_related()` for many-to-many
- Implement pagination for large datasets
- Cache frequently accessed data

### WebSocket Optimization

- Connection pooling
- Message compression
- Automatic reconnection
- Heartbeat/ping-pong

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Authors & Contact

**Developed by:** MANOVIGNESH S

- **Email:** [manoat7575@gmail.com](mailto:manoat7575@gmail.com)
- **GitHub:** [@MANOVIGNESH-S](https://github.com/MANOVIGNESH-S)
- **Project Link:** [https://github.com/MANOVIGNESH-S/car-rental-backend](https://github.com/MANOVIGNESH-S/car-rental-backend)

---

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) - Python SQL toolkit
- [MongoDB](https://www.mongodb.com/) - NoSQL database
- [PostgreSQL](https://www.postgresql.org/) - Relational database
- [Twilio](https://www.twilio.com/) - SMS service
- [Jinja2](https://jinja.palletsprojects.com/) - Template engine
- [Uvicorn](https://www.uvicorn.org/) - ASGI server

---

**Found a bug?** [Create an issue](https://github.com/MANOVIGNESH-S/car-rental-backend/issues)

**Have a feature request?** [Start a discussion](https://github.com/MANOVIGNESH-S/car-rental-backend/discussions)

---

**Made with ❤️ by [MANOVIGNESH S](https://github.com/MANOVIGNESH-S)**