# Authentication & Role Documentation

**Project:** Car Rental System (FastAPI + gRPC)

**Version:** v2.0

**Last Updated:** 15-Nov-2025

## Overview

This document explains how **authentication** and **role-based access control (RBAC)** are implemented in the **Car Rental System** backend built with **FastAPI** and **gRPC**.

It covers login/registration flow, token management, and permissions assigned to each user role.

## Authentication Flow

| **Step**                | **Description**                                                          |
| :---------------------- | :----------------------------------------------------------------------- |
| **1. Register**         | User registers using email/phone and password.                           |
| **2. Login**            | System verifies credentials and issues both Access and Refresh tokens.   |
| **3. Access Token**     | Short-lived JWT (15 min) used for authenticated API requests.            |
| **4. Refresh Token**    | Long-lived JWT (7 days) used to generate new access tokens.              |
| **5. Token Revocation** | Logout invalidates the refresh token (stored in DB).                     |
| **6. Protected Routes** | Middleware verifies token validity and user role before allowing access. |

## JWT Token Example

    {
      "sub": "12",
      "email": "jack@gmail.com",
      "account_type": "user",
      "scopes": [
        "users:read",
        "users:update",
        "vehicles:read",
        "vehicles:search",
        "bookings:create",
        "bookings:read",
        "bookings:cancel",
        "bookings:extend",
        "payments:create",
        "payments:read",
        "loyalty:read",
        "loyalty:redeem",
        "offers:read",
        "offers:apply",
        "reviews:create",
        "reviews:read"
      ],
      "exp": 1731677380,
      "jti": "c58e8ca0-02d7-41b6-a383-96b0b51da366"
    }

## Authentication Endpoints

| **Method** | **Endpoint** | **Description** | **Auth Required** |
| :------- | :------------------------ | :------------------------------ | :--------------    |
| **POST** | `/auth/register`          | Register new user               | ❌ No             |
| **POST** | `/auth/login`             | Login and get JWT tokens        | ❌ No             |
| **POST** | `/auth/refresh`           | Refresh expired access token    | ✅ Yes            |
| **POST** | `/auth/logout`            | Logout and revoke refresh token | ✅ Yes            |
| **POST** | `/auth/forgot-password`   | Request password reset OTP      | ❌ No             |
| **POST** | `/auth/reset-password`    | Reset password using OTP        | ❌ No             |


## Role-Based Access Control (RBAC)

| **Role** | **Description** | **Example Permissions** |
| :-------- | :-------------------------------------------------------------- | :------------------------------------------------------------------------------------------- |
| **Admin** | Full system control and management                            | Manage users, vehicles, bookings, payments, offers, reviews, loyalty, documents, analytics |
| **User** | Regular customer who rents vehicles and manages their profile | Create bookings, view own bookings, make payments, earn loyalty points, write reviews      |

## Role permissions matrix

| **Resource** | **Action** | **Admin** | **User** |
| :---------------- | :--------------- | :-------: | :----------------- |
| **Users** | Create           | ✅        | ❌ (Self-register) |
| **Users** | Read             | ✅        | ✅ (Self Only)     |
| **Users** | Update           | ✅        | ✅ (Self Only)     |
| **Users** | Delete           | ✅        | ❌                 |
| **Vehicles** | Create           | ✅        | ❌                 |
| **Vehicles** | Read             | ✅        | ✅                 |
| **Vehicles** | Update           | ✅        | ❌                 |
| **Vehicles** | Delete           | ✅        | ❌                 |
| **Bookings** | Create           | ✅        | ✅                 |
| **Bookings** | Read             | ✅        | ✅ (Own Only)      |
| **Bookings** | Update           | ✅        | ✅ (Own Only)      |
| **Bookings** | Cancel           | ✅        | ✅ (Own Only)      |
| **Bookings** | Extend           | ✅        | ✅ (Own Only)      |
| **Bookings** | Reschedule       | ✅        | ✅ (Own Only)      |
| **Bookings** | Car Change       | ✅        | ✅ (Own Only)      |
| **Bookings** | Pickup/Return    | ✅        | ❌                 |
| **Payments** | Create           | ✅        | ✅                 |
| **Payments** | Read             | ✅        | ✅ (Own Only)      |
| **Payments** | Refund           | ✅        | ❌                 |
| **Payments** | Approve Refund   | ✅        | ❌                 |
| **Offers** | Create           | ✅        | ❌                 |
| **Offers** | Read             | ✅        | ✅                 |
| **Offers** | Apply            | ✅        | ✅                 |
| **Reviews** | Create           | ✅        | ✅                 |
| **Reviews** | Read             | ✅        | ✅                 |
| **Reviews** | Delete           | ✅        | ❌                 |
| **Loyalty** | View Points      | ✅        | ✅ (Self Only)     |
| **Loyalty** | Redeem Points    | ✅        | ✅ (Self Only)     |
| **Loyalty** | Manage           | ✅        | ❌                 |
| **Documents** | Upload           | ✅        | ✅                 |
| **Documents** | Verify           | ✅        | ❌                 |
| **Analytics** | View Reports     | ✅        | ❌                 |
| **Notifications** | Send             | ✅        | ❌                 |
| **Notifications** | Read             | ✅        | ✅ (Own Only)      |

## Middleware & Token Validation

All protected routes include a dependency that validates tokens and roles.

## sample exmaple:

    from fastapi import APIRouter, Depends
    from app.core.security import require_user
    from app.schemas.users import UserResponse

    router = APIRouter()
    
    @router.get(
        "/profile", 
        response_model=UserResponse,
        description="Retrieve the profile details of the logged-in user.")
    def get_my_profile(
        user = Depends(require_user),
        db: Session = Depends(get_db)):
        """User can view only their own profile"""
        return user

- `get_current_account()` performs:
    - JWT decoding and signature validation
    - Token expiry check
    - Revocation status check (in DB)
    - Returns User or Admin object

## Role based dependency

    from fastapi import Security
    from fastapi.security import SecurityScopes
    
    def get_current_account_with_scopes(
        security_scopes: SecurityScopes,
        token: str = Depends(oauth2_scheme)):
        """
        Validates token and checks if user has required scopes
        """
        account = get_current_account(token)
        
        # Get user's scopes from token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_scopes = payload.get("scopes", [])
        
        # Check if user has required scopes
        for scope in security_scopes.scopes:
            if scope not in user_scopes:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Not enough permissions. Required: {scope}"
                )
        
        return account

## usage example:

    from app.core.security import require_admin
    
    @router.get(
        "/users/", 
        response_model=List[UserResponse],
        description="Retrieve a list of all registered users. Accessible only by Admins.")
    def get_all_users(
        admin = Depends(require_admin),
        db: Session = Depends(get_db)):
        """Admin can view all users"""
        return get_all_users_from_db(db)

## Token Expiry Policy

| **Token Type** | **Lifetime** | **Storage** | **Rotation** |
| :---------------- | :----------- | :-------------------- | :---------------------------- |
| **Access Token** | 15 minutes   | In-memory / Header    | Auto-rotated via refresh      |
| **Refresh Token** | 7 days       | PostgreSQL Database | Revoked on logout or expiry |

## Example Sequence (Login → Access → Refresh → Logout)

1.  User logs in (`POST /auth/login`) → receives Access + Refresh.
2.  Access API (e.g., `GET /bookings/`) using Access token.
3.  When Access token expires (after 15 min) → send Refresh token to `POST /auth/refresh`.
4.  New Access token issued.
5.  On logout (`POST /auth/logout`) → Refresh token revoked in DB.