# System Architecture Document

## Car Rental System

**Version:** 2.0

**Last Updated:** November 2025

**Technology Stack:** FastAPI + gRPC + PostgreSQL + MongoDB

1. Executive Summary

The Car Rental System is a microservices-based platform built using FastAPI, gRPC, PostgreSQL, and MongoDB to manage vehicle rentals, bookings, payments, loyalty programs, and users efficiently. It enables customers to browse vehicles, make bookings (hourly or daily), and manage payments (including extensions and refunds), while providing administrators tools for managing vehicles, offers, document verification, and analytics. The system uses JWT-based authentication with OAuth2 scopes, follows a microservices architecture with gRPC for internal communication, and employs a hybrid database design.

2. System Overview

2.1 Purpose

* Centralized management of vehicles, bookings, users, and payments
* Role-based access for administrators and customers
* Real-time booking availability and revenue tracking
* Secure authentication and authorization
* Multi-payment support (initial, extensions, refunds)
* Loyalty rewards and document verification

2.2 Key Features

* Vehicle management (CRUD, hourly/daily pricing, availability)
* Online booking (hourly/daily) and modifications (extend, cancel, reschedule)
* Multi-payment handling (initial, adjustments, refunds) via gRPC
* Loyalty program and offer/discount management
* Role-based access control (Admin, User)
* Document verification system
* Real-time notifications (WebSocket, Email, SMS)
* Analytics and reporting

3. High Level Architecture

┌────────────────────────────────────────────────────────────────────┐
│                          Client Layer                              │
│    (Angular Web App, React Native Mobile App, Admin Dashboard)    │
└──────────────────────────────┬─────────────────────────────────────┘
                               │ HTTPS/REST + WebSocket
                               │
┌──────────────────────────────▼─────────────────────────────────────┐
│                       FastAPI Gateway Layer                        │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │              Authentication Middleware                     │   │
│  │   (JWT Validation + OAuth2 Scopes + Role-Based Access)    │   │
│  └──────────────────────┬─────────────────────────────────────┘   │
│                         │                                          │
│  ┌──────────────────────▼─────────────────────────────────────┐   │
│  │                   API Router Layer                         │   │
│  │  • /auth        • /users       • /vehicles                 │   │
│  │  • /bookings    • /payments    • /offers                   │   │
│  │  • /loyalty     • /reviews     • /documents                │   │
│  │  • /notifications • /analytics                             │   │
│  └──────────────────────┬─────────────────────────────────────┘   │
│                         │                                          │
│  ┌──────────────────────▼─────────────────────────────────────┐   │
│  │                Business Logic Layer                        │   │
│  │  • Booking Service    • Payment Service                    │   │
│  │  • Loyalty Service    • Offer Service                      │   │
│  │  • Notification Service • Document Service                 │   │
│  │  • Vehicle Service    • Review Service                     │   │
│  └──────────────────┬───────────┬───────────────────────────┬─┘   │
│                     │           │                           │     │
│          ┌──────────▼──┐  ┌────▼─────┐  ┌────────────────▼──┐   │
│          │   REST API  │  │   gRPC   │  │   WebSocket       │   │
│          │   Endpoints │  │  Services│  │   Connections     │   │
│          └──────────┬──┘  └────┬─────┘  └────────────────┬──┘   │
└─────────────────────┼──────────┼─────────────────────────┼───────┘
                      │          │                         │
        ┌─────────────┼──────────┼─────────────────────────┼────────┐
        │             │          │                         │        │
┌───────▼──────┐ ┌───▼──────┐ ┌─▼──────────┐ ┌───────────▼──────┐ │
│  PostgreSQL  │ │   gRPC   │ │  MongoDB   │ │  External APIs   │ │
│ (Primary DB) │ │  Server  │ │ (Logs/     │ │  • Email (SMTP)  │ │
│              │ │  (Port   │ │ Notifs)    │ │  • SMS (Twilio)  │ │
│ • Users      │ │  50051)  │ │            │ │  • Storage       │ │
│ • Vehicles   │ │          │ │ • Logs     │ │    (GitHub/S3)   │ │
│ • Bookings   │ │• Payment │ │ • Notifs   │ └──────────────────┘ │
│ • Payments   │ │  Service │ │ • Backups  │                      │
│ • Loyalty    │ │          │ │            │                      │
│ • Offers     │ └──────────┘ └────────────┘                      │
│ • Reviews    │                                                   │
│ • Documents  │                                                   │
└──────────────┘                                                   │

4. Component Architecture

4.1 Application Layer Components

* **Authentication & Authorization Service**
    * JWT token creation/validation (Access + Refresh)
    * Password hashing (bcrypt)
    * Role-based access control (Admin, User)
    * OAuth2 with scopes for fine-grained permissions

* **User Management Service**
    * User registration with email/phone verification
    * Profile updates and password reset
    * Document upload

* **Vehicle Management Service**
    * Vehicle CRUD operations
    * Pricing (hourly and daily rates)
    * Availability management and search

* **Booking Management Service**
    * Booking creation (hourly or daily)
    * Availability checking (vehicle/user overlap)
    * Modifications: Extend, Reschedule, Car Change, Cancel
    * Automatic cancellation fee calculation

* **Payment & Refund Service (gRPC)**
    * Multi-payment architecture (initial, adjustment, refund)
    * Refund approvals queue for admins
    * Transaction logging

* **Loyalty & Rewards Service**
    * Tiered membership (Bronze, Silver, Gold, Platinum)
    * Points earning and redemption
    * Referral system

* **Offer & Discount Service**
    * Offer creation and validation
    * Discount application (percentage, fixed)
    * Usage and expiry tracking

* **Document Verification Service**
    * Document upload and admin verification workflow
    * Expiry tracking

* **Notification Service**
    * Multi-channel (WebSocket, Email, SMS)
    * Triggered on booking, payment, and auth events

* **Reporting & Analytics Service**
    * Revenue reports
    * Booking statistics
    * Vehicle utilization

4.2 Data Layer Components

* **PostgreSQL Database**
    * Primary relational data store (Users, Vehicles, Bookings, Payments, Loyalty, Offers, Documents, etc.)
    * ACID compliance for all transactions

* **MongoDB Database**
    * NoSQL storage for flexible data
    * Real-time notifications, system logs, and audit trails

* **gRPC Server (Port 50051)**
    * Hosts high-performance internal microservices (e.g., PaymentService)
    * Handles inter-service communication

5. Database Schema Overview

**Key Entities**

* **Users:** Customer accounts, profiles, and auth info.
* **Admins:** Administrator accounts and permissions.
* **Vehicles:** Vehicle inventory, categories, pricing (hourly/daily).
* **Bookings:** Customer reservations, status, history, and modifications (extensions, etc.).
* **Payments:** Transaction records, type (initial, adjustment, refund), status.
* **Loyalty_Accounts:** User loyalty profiles, total points, membership level.
* **Offers:** Discount campaigns, codes, rules, and validity.
* **Reviews:** Customer feedback and ratings.
* **User_Documents:** License/ID verification, status, expiry.

6. Data Flow Diagrams

6.1 Customer Login & Vehicle Search Flow

    Customer → API Gateway → FastAPI
            │
            ▼
    Auth Middleware
    (Verify JWT)
            │
            ▼
    /vehicles?category=suv
            │
            ▼
    Business Logic
    (Apply filters, check availability)
            │
            ▼
    SQLAlchemy ORM
            │
            ▼
    PostgreSQL
            │
            ▼
    (Fetch vehicle list with pricing)
            │
            ▼
    Return JSON Response

6.2 Booking Creation Flow

    Customer → Create Booking → API Gateway → FastAPI
            │
            ▼
    Auth Middleware
    (Verify Role: User, Scope: bookings:create)
            │
            ▼
    /bookings/
            │
            ▼
    Validate Input
    (Date range, hourly/daily, vehicle availability)
            │
            ▼
    Check Authorization
    (User overlap, license verification)
            │
            ▼
    Apply Offer Code (if provided)
            │
            ▼
    Database Transaction
    (Create booking + booking_history)
            │
            ▼
    Calculate Pricing
    (Base + tax + deposit)
            │
            ▼
    Return Booking Response

7. Security Architecture

7.1 Authentication Flow

sequenceDiagram
    participant User
    participant API
    participant DB
    
    User->>API: POST /auth/login (email, password)
    API->>DB: Verify credentials (bcrypt)
    DB-->>API: User found
    API->>API: Generate Access Token (15 min)
    API->>API: Generate Refresh Token (7 days)
    API->>DB: Store Refresh Token
    API-->>User: Access Token + Refresh Token
    
    User->>API: GET /bookings/ (Authorization: Bearer <token>)
    API->>API: Validate JWT + Check Scopes
    API->>DB: Fetch bookings
    DB-->>API: Booking list
    API-->>User: Bookings Response
    
    Note over User,API: Access Token expires
    
    User->>API: POST /auth/refresh (Refresh Token)
    API->>DB: Verify Refresh Token
    DB-->>API: Token valid
    API->>API: Generate new Access Token
    API-->>User: New Access Token
    
    User->>API: POST /auth/logout (Refresh Token)
    API->>DB: Revoke Refresh Token
    DB-->>API: Token revoked
    API-->>User: 200 OK

7.2 Authorization Matrix (Car Rental System)

| Role | Vehicles | Bookings | Payments | Refunds | Documents | Offers | Reports |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Admin** | Full | Full | Full | Approve | Verify | Manage | Full |
| **User** | Read | Own Only | Own Only | Request | Upload | Apply | None |

7.3 Security Measures

* Passwords hashed using **bcrypt** with a cost factor of 12.
* Short-lived Access Tokens (15 min) and DB-stored Refresh Tokens (7 days).
* **OAuth2 with scopes** for fine-grained endpoint authorization.
* Pydantic models for all input validation to prevent malformed data.
* SQLAlchemy ORM used for parameterized queries, preventing SQL injection.
* Rate limiting on authentication and sensitive endpoints.
* CORS restricted to approved frontend domains.
* Audit logging of key events (auth, payments, admin actions) to MongoDB.

8. Technology Stack Summary

| **Layer** | **Technology** | **Purpose** |
| :-------------------- | :-------------------- | :------------------------------ |
| API Framework | FastAPI 0.104+ | RESTful API server + WebSocket  |
| Language | Python 3.10+ | Core backend logic              |
| Microservices | gRPC + protobuf | Inter-service communication     |
| ORM | SQLAlchemy 2.0 | PostgreSQL abstraction          |
| Database (Primary) | PostgreSQL 15+ | Relational data store           |
| Database (Secondary) | MongoDB 6.0+ | NoSQL for logs/notifications  |
| Authentication | JWT + OAuth2 | Secure token-based auth         |
| Password Hashing | bcrypt | Password security               |
| Validation | Pydantic v2 | Input/output validation         |
| Documentation | OpenAPI/Swagger | Auto-generated API docs         |

9. Code Structure

app/
│
├── api/                          # API Layer
│   └── routers/                  # API Endpoints
│       ├── auth.py               # Authentication
│       ├── users.py              # User management
│       ├── vehicles.py           # Vehicle management
│       ├── bookings.py           # Booking operations
│       ├── payments.py           # Payment operations
│       ├── loyalty.py            # Loyalty program
│       ├── offers.py             # Offer management
│       ├── reviews.py            # Review system
│       ├── documents.py          # Document verification
│       ├── notifications.py      # Notification center
│       └── analytics.py          # Analytics & reports
│
├── core/                         # Core App Configuration
│   ├── config.py                 # Environment settings
│   ├── database.py               # DB connections (PG + Mongo)
│   ├── security.py               # JWT handlers, dependencies
│   ├── websocket.py              # WebSocket manager
│   ├── email.py                  # Email service
│   └── sms.py                    # SMS service
│
├── models/                       # SQLAlchemy ORM Models
│   ├── users.py                  # User + Admin
│   ├── vehicles.py               # Vehicle
│   ├── bookings.py               # Booking + History + Actions
│   ├── payments.py               # Payment
│   ├── loyalty.py                # LoyaltyAccount + Transactions
│   ├── offers.py                 # Offer + Usage
│   ├── reviews.py                # Review
│   └── documents.py              # UserDocuments + Licenses
│
├── schemas/                      # Pydantic Schemas
│   ├── users.py                  # User DTOs
│   ├── vehicles.py               # Vehicle DTOs
│   ├── bookings.py               # Booking DTOs
│   ├── payments.py               # Payment DTOs
│   └── ... (loyalty, offers, etc)
│
├── services/                     # Business Logic Layer
│   ├── user_service.py           # User operations
│   ├── vehicle_service.py        # Vehicle operations
│   ├── booking_service.py        # Booking logic
│   ├── payment_service.py        # Payment logic
│   └── ... (loyalty, offer, etc)
│
├── grpc/                         # gRPC Layer
│   ├── protos/                   # Protocol Buffers
│   │   └── payment.proto         # Payment service definition
│   ├── generated/                # Auto-generated gRPC code
│   └── payment_grpc_service.py   # Payment service implementation
│
├── utils/                        # Utility Functions
│   ├── helpers.py                # Common helpers
│   └── github_storage.py         # File upload
│
├── tests/                        # Test Suite
│   ├── test_users.py
│   ├── test_bookings.py
│   └── test_payments.py
│
├── main.py                       # FastAPI entry point
├── requirements.txt              # Python dependencies
└── README.md                     # Project documentation

9. Contact & Support

**Developer:** MANOVIGNESH-S
**Email:** manoat7575@gmail.com
**Documentation:** http://127.0.0.1:8000/docs