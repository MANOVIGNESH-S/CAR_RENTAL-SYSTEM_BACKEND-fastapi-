# Car Rental Backend – API Documentation

**Version:** 1.0.0  
**Base URL:** `https://api.carrental.in/api/v1/`  
**Framework:** FastAPI  
**Last Updated:** 01 Nov 2025  
**Authentication:** JWT Bearer Token (`Authorization: Bearer <access_token>`)  
**Content Type:** `application/json`  

---

## Overview

The **Car Rental Backend System** is a robust and scalable API built with **FastAPI** for managing car rentals, bookings, payments, and notifications.  
It supports **role-based access control (RBAC)** for **Admin**, **Staff**, and **User**, ensuring secure and efficient workflow automation.

---

## Roles & Permissions

| Role | Capabilities |
| --- | --- |
| **Admin** | Full system access, manage users, vehicles, bookings, and payments |
| **User** | Browse vehicles, create bookings, make payments, and view personal data |

---

## API Endpoints

1. Authentication

    1. Register New User

    Method	Endpoint	Auth	Description
    POST	/auth/register	❌ No	Register a new user account

    Request Body:

    json
    {
    "firstName": "james",
    "lastName": "bond",
    "email": "james@gmail.com",
    "phone": "9000000007",
    "password": "jamesbond",
    "roleId": 2,
    "registrationSource": "web"
    }

    Response:

    json
    {
    "message": "User registered successfully",
    "userId": 9,
    "email": "james@gmail.com"
    }

    2. User Login

    Method	Endpoint	Auth	Description
    POST	/auth/login	❌ No	Authenticate user and issue JWT tokens

    Request Body:

    json
    {
    "username": "admin@gmail.com",
    "password": "Admin@123"
    }

    Response:

    json
    {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZW1haWwiOiJhZG1pbkBnbWFpbC5jb20iLCJhY2NvdW50X3R5cGUiOiJhZG1pbiIsInNjb3BlcyI6WyJ1c2VyczpyZWFkIiwidXNlcnM6dXBkYXRlIiwidmVoaWNsZXM6cmVhZCIsInZlaGljbGVzOnNlYXJjaCIsImJvb2tpbmdzOmNyZWF0ZSIsImJvb2tpbmdzOnJlYWQiLCJib29raW5nczpjYW5jZWwiLCJib29raW5nczpleHRlbmQiLCJwYXltZW50czpjcmVhdGUiLCJwYXltZW50czpyZWFkIiwibG95YWx0eTpyZWFkIiwibG95YWx0eTpyZWRlZW0iLCJvZmZlcnM6cmVhZCIsIm9mZmVyczphcHBseSIsInJldmlld3M6Y3JlYXRlIiwicmV2aWV3czpyZWFkIiwidXNlcnM6ZGVsZXRlIiwidXNlcnM6Y3JlYXRlIiwidmVoaWNsZXM6Y3JlYXRlIiwidmVoaWNsZXM6dXBkYXRlIiwidmVoaWNsZXM6ZGVsZXRlIiwiYm9va2luZ3M6bWFuYWdlIiwicGF5bWVudHM6cmVmdW5kIiwibG95YWx0eTptYW5hZ2UiLCJvZmZlcnM6Y3JlYXRlIiwib2ZmZXJzOm1hbmFnZSIsInJldmlld3M6ZGVsZXRlIiwicmJhYzptYW5hZ2UiLCJhZG1pbjptYW5hZ2UiLCJib29raW5nczp3cml0ZSIsImJvb2tpbmdzOmRlbGV0ZSIsInBheW1lbnRzOndyaXRlIiwidmVoaWNsZXM6d3JpdGUiXSwiZXhwIjoxNzYyMTI3Mjk2LCJqdGkiOiI2ODkxOGFjNS0wMGU2LTRmYTgtOTJkOS1mYzdkNDIxOWRlMTMifQ.IQ4xz8TWU_8T7HkS5AUZ6aIBJ8JHDzTnSUBHs4pJOF0",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiI1YjA2ZmViZS05ZDBiLTQzOWEtYWNmNS01ZmJhZTE2ZTRjNjEiLCJleHAiOjE3NjI2NDU2OTZ9.a_RuYSiZIfMFSabyyPKSJe6xhI4JLisgvqnpXcXXMZU",
    "token_type": "bearer",
    "expires_in": 86400,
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
        "reviews:read",
        "users:delete",
        "users:create",
        "vehicles:create",
        "vehicles:update",
        "vehicles:delete",
        "bookings:manage",
        "payments:refund",
        "loyalty:manage",
        "offers:create",
        "offers:manage",
        "reviews:delete",
        "rbac:manage",
        "admin:manage",
        "bookings:write",
        "bookings:delete",
        "payments:write",
        "vehicles:write"
    ]
    }

    3. Refresh Access Token

    Method	Endpoint	Auth	Description
    POST	/auth/refresh	✅ Yes	Generate new access token using refresh token

    Request Headers:

    text
    Authorization: Bearer <refresh_token>

    Response:

    json
    {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5IiwiZW1haWwiOiJqYW1lc0BnbWFpbC5jb20iLCJhY2NvdW50X3R5cGUiOiJ1c2VyIiwic2NvcGVzIjpbInVzZXJzOnJlYWQiLCJ1c2Vyczp1cGRhdGUiLCJ2ZWhpY2xlczpyZWFkIiwidmVoaWNsZXM6c2VhcmNoIiwiYm9va2luZ3M6Y3JlYXRlIiwiYm9va2luZ3M6cmVhZCIsImJvb2tpbmdzOmNhbmNlbCIsImJvb2tpbmdzOmV4dGVuZCIsInBheW1lbnRzOmNyZWF0ZSIsInBheW1lbnRzOnJlYWQiLCJsb3lhbHR5OnJlYWQiLCJsb3lhbHR5OnJlZGVlbSIsIm9mZmVyczpyZWFkIiwib2ZmZXJzOmFwcGx5IiwicmV2aWV3czpjcmVhdGUiLCJyZXZpZXdzOnJlYWQiLCJib29raW5nczp3cml0ZSJdLCJleHAiOjE3NjIxNDk4OTQsImp0aSI6IjEyZmUzY2I0LTdkNjYtNDNjYy05ZmM0LTNjYWRlOWE4ZDg3OCJ9.XY7T5bmqXV1rdZlxgd1H9-6XkM3SIvyAeSBMb2VtbN4",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5IiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6ImMwOGZiN2E5LThkNDMtNDI4Yi1iNzdlLTVjY2MxNjU5MWM5MSIsImV4cCI6MTc2MjY2ODI5NH0.GcW8740NXvgaRkmMdasfyZ-hFi6c8ejNsU184tW6GMg",
    "token_type": "bearer",
    "expires_in": 86400,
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
        "reviews:read",
        "bookings:write"
    ]
    }

    4. Logout

    Method	Endpoint	Auth	Description
    POST	/auth/logout	✅ Yes	Invalidate current user session

    Request Headers:

    text
    Authorization: Bearer <access_token>

    Response:

    json
    {
    "message": "Successfully logged out"
    }

    5. Get Current User

    Method	Endpoint	Auth	Description
    GET	/auth/me	✅ Yes	Get authenticated user's profile information
    
    Request Headers:

    text
    Authorization: Bearer <access_token>

    Response:

    json
    {
        "firstName": "james",
        "lastName": "bond",
        "email": "james@gmail.com",
        "phone": "9000000007",
        "id": 9,
        "roleId": 2,
        "fullName": "james bond",
        "status": "active",
        "isEmailVerified": false,
        "isPhoneVerified": false,
        "registrationSource": "web",
        "createdAt": "2025-11-02T10:51:02.548345+05:30",
        "updatedAt": "2025-11-02T11:41:33.978075+05:30",
        "lastLoginAt": "2025-11-02T11:41:34.166926+05:30"
    }

    Token Expiration:

    Access Token: 24 hours (1440 minutes)

    Refresh Token: 7 days

2. Access Control

    1. Create new Role

        Method	Endpoint	Auth	Description
        POST	/rbac/roles	✅ Yes (Admin Only)	Create a new role

        Request body:

        {
        "roleName": "Manager",
        "description": "Booking manager to confirm and End Rentals"
        }

        	
        Response body
        {
        "roleName": "manager",
        "description": "Booking manager to confirm and End Rentals",
        "id": 3,
        "createdByAdminId": 1,
        "isSystemRole": false,
        "createdAt": "2025-11-02T11:49:27.556103+05:30",
        "updatedAt": "2025-11-02T11:49:27.556103+05:30"
        }

    2. List RBAC Roles:

        Method	Endpoint	Auth	Description
        GET	/rbac/roles	✅ Yes (Admin Only)	Get list of all roles in the system

        Request URL
        http://127.0.0.1:8000/rbac/roles

        	
        Response body
        [
        {
            "roleName": "admin",
            "description": "Administrator with full system access",
            "id": 1,
            "createdByAdminId": null,
            "isSystemRole": true,
            "createdAt": "2025-10-29T11:30:24.325493+05:30",
            "updatedAt": "2025-10-29T11:30:24.325493+05:30"
        },
        {
            "roleName": "user",
            "description": "Regular customer with full access",
            "id": 2,
            "createdByAdminId": 1,
            "isSystemRole": true,
            "createdAt": "2025-10-29T11:51:52.082600+05:30",
            "updatedAt": "2025-10-29T11:51:52.082600+05:30"
        },
        {
            "roleName": "manager",
            "description": "Booking manager to confirm and End Rentals",
            "id": 3,
            "createdByAdminId": 1,
            "isSystemRole": false,
            "createdAt": "2025-11-02T11:49:27.556103+05:30",
            "updatedAt": "2025-11-02T11:49:27.556103+05:30"
        }
        ]
    
    3. Get Role by ID

        Method	Endpoint	Auth	Description
        GET	/rbac/roles/{role_id}	✅ Yes (Admin Only)	Get role details with assigned permissions

        Request URL
        http://127.0.0.1:8000/rbac/roles/3

        	
        Response body
        Download
        {
        "roleName": "manager",
        "description": "Booking manager to confirm and End Rentals",
        "id": 3,
        "createdByAdminId": 1,
        "isSystemRole": false,
        "createdAt": "2025-11-02T11:49:27.556103+05:30",
        "updatedAt": "2025-11-02T11:49:27.556103+05:30",
        "permissions": []
        }

        4. Update Role

            Method	Endpoint	Auth	Description
            PUT	/rbac/roles/{role_id}	✅ Yes (Admin Only)	Update role name or description

            Path Parameters:

            Parameter	Type	Required	Description
            role_id	integer	✅ Yes	Role ID

            Request Body:

            JSON
            {
            "roleName": "Booking Coordinator",
            "description": "Manages all booking operations and vehicle assignments"
            }

            Response Body:
            {
            "roleName": "manager",
            "description": "also can manages bookings",
            "id": 3,
            "createdByAdminId": 1,
            "isSystemRole": false,
            "createdAt": "2025-11-02T11:49:27.556103+05:30",
            "updatedAt": "2025-11-02T11:56:55.332812+05:30"
            }

        5. Delete Role

            Method	Endpoint	Auth	Description
            DELETE	/rbac/roles/{role_id}	✅ Yes (Admin Only)	Delete a custom role

            Request URL
            http://127.0.0.1:8000/rbac/roles/3

	
            Response body
            {
            "message": "Role 'manager' deleted successfully"
            }
        
        6. Create Permission

            Method	Endpoint	Auth	Description
            POST	/rbac/permissions	✅ Yes (Admin Only)	Create a new permission

            Request Body

            {
            "permissionName": "bookings:alter",
            "module": "Bookings",
            "description": "Allow manage"
            }
            	
            Response body
            Download
            {
            "permissionName": "bookings:alter",
            "module": "Bookings",
            "description": "Allow manage",
            "id": 35,
            "createdAt": "2025-11-02T12:06:14.310038+05:30"
            }

        7. List Permissions:

            Request URL
            http://127.0.0.1:8000/rbac/permissions

            Response body
            [
            {
                "permissionName": "users:read",
                "module": "Users",
                "description": "View own profile",
                "id": 1,
                "createdAt": "2025-10-29T11:51:52.135223+05:30"
            },
            {
                "permissionName": "users:update",
                "module": "Users",
                "description": "Update own profile",
                "id": 2,
                "createdAt": "2025-10-29T11:51:52.173385+05:30"
            },
            {
                "permissionName": "vehicles:read",
                "module": "Vehicles",
                "description": "View available vehicles",
                "id": 3,
                "createdAt": "2025-10-29T11:51:52.182807+05:30"
            },
            {
                "permissionName": "vehicles:search",
                "module": "Vehicles",
                "description": "Search and filter vehicles",
                "id": 4,
                "createdAt": "2025-10-29T11:51:52.190392+05:30"
            },
            {
                "permissionName": "bookings:create",
                "module": "Bookings",
                "description": "Create new bookings",
                "id": 5,
                "createdAt": "2025-10-29T11:51:52.198904+05:30"
            },
            {
                "permissionName": "bookings:read",
                "module": "Bookings",
                "description": "View own bookings",
                "id": 6,
                "createdAt": "2025-10-29T11:51:52.206635+05:30"
            },
            {
                "permissionName": "bookings:cancel",
                "module": "Bookings",
                "description": "Cancel own bookings",
                "id": 7,
                "createdAt": "2025-10-29T11:51:52.214564+05:30"
            },
            {
                "permissionName": "bookings:extend",
                "module": "Bookings",
                "description": "Extend booking duration",
                "id": 8,
                "createdAt": "2025-10-29T11:51:52.221636+05:30"
            },
            {
                "permissionName": "payments:create",
                "module": "Payments",
                "description": "Make payments",
                "id": 9,
                "createdAt": "2025-10-29T11:51:52.228853+05:30"
            },
            {
                "permissionName": "payments:read",
                "module": "Payments",
                "description": "View payment history",
                "id": 10,
                "createdAt": "2025-10-29T11:51:52.235482+05:30"
            },
            {
                "permissionName": "loyalty:read",
                "module": "Loyalty",
                "description": "View loyalty points",
                "id": 11,
                "createdAt": "2025-10-29T11:51:52.243042+05:30"
            },
            {
                "permissionName": "loyalty:redeem",
                "module": "Loyalty",
                "description": "Redeem loyalty points",
                "id": 12,
                "createdAt": "2025-10-29T11:51:52.249276+05:30"
            },
            {
                "permissionName": "offers:read",
                "module": "Offers",
                "description": "View available offers",
                "id": 13,
                "createdAt": "2025-10-29T11:51:52.256246+05:30"
            },
            {
                "permissionName": "offers:apply",
                "module": "Offers",
                "description": "Apply offers to bookings",
                "id": 14,
                "createdAt": "2025-10-29T11:51:52.263332+05:30"
            },
            {
                "permissionName": "reviews:create",
                "module": "Reviews",
                "description": "Write vehicle reviews",
                "id": 15,
                "createdAt": "2025-10-29T11:51:52.267774+05:30"
            },
            {
                "permissionName": "reviews:read",
                "module": "Reviews",
                "description": "View reviews",
                "id": 16,
                "createdAt": "2025-10-29T11:51:52.275753+05:30"
            },
            {
                "permissionName": "users:delete",
                "module": "Users",
                "description": "Delete users",
                "id": 17,
                "createdAt": "2025-10-29T12:21:10.580766+05:30"
            },
            {
                "permissionName": "users:create",
                "module": "Users",
                "description": "Create new users",
                "id": 18,
                "createdAt": "2025-10-29T12:21:10.625737+05:30"
            },
            {
                "permissionName": "vehicles:create",
                "module": "Vehicles",
                "description": "Add new vehicles",
                "id": 19,
                "createdAt": "2025-10-29T12:21:10.633927+05:30"
            },
            {
                "permissionName": "vehicles:update",
                "module": "Vehicles",
                "description": "Update vehicle details",
                "id": 20,
                "createdAt": "2025-10-29T12:21:10.644877+05:30"
            },
            {
                "permissionName": "vehicles:delete",
                "module": "Vehicles",
                "description": "Delete vehicles",
                "id": 21,
                "createdAt": "2025-10-29T12:21:10.651629+05:30"
            },
            {
                "permissionName": "bookings:manage",
                "module": "Bookings",
                "description": "Manage all bookings",
                "id": 22,
                "createdAt": "2025-10-29T12:21:10.658259+05:30"
            },
            {
                "permissionName": "payments:refund",
                "module": "Payments",
                "description": "Process refunds",
                "id": 23,
                "createdAt": "2025-10-29T12:21:10.675720+05:30"
            },
            {
                "permissionName": "loyalty:manage",
                "module": "Loyalty",
                "description": "Manage loyalty program",
                "id": 24,
                "createdAt": "2025-10-29T12:21:10.686176+05:30"
            },
            {
                "permissionName": "offers:create",
                "module": "Offers",
                "description": "Create new offers",
                "id": 25,
                "createdAt": "2025-10-29T12:21:10.695312+05:30"
            },
            {
                "permissionName": "offers:manage",
                "module": "Offers",
                "description": "Manage all offers",
                "id": 26,
                "createdAt": "2025-10-29T12:21:10.707390+05:30"
            },
            {
                "permissionName": "reviews:delete",
                "module": "Reviews",
                "description": "Delete reviews",
                "id": 27,
                "createdAt": "2025-10-29T12:21:10.712446+05:30"
            },
            {
                "permissionName": "rbac:manage",
                "module": "RBAC",
                "description": "Manage roles and permissions",
                "id": 28,
                "createdAt": "2025-10-29T12:21:10.722620+05:30"
            },
            {
                "permissionName": "admin:manage",
                "module": "Admin",
                "description": "Manage admin accounts",
                "id": 29,
                "createdAt": "2025-10-29T12:21:10.728417+05:30"
            },
            {
                "permissionName": "bookings:write",
                "module": "Bookings",
                "description": "Create and update bookings",
                "id": 30,
                "createdAt": "2025-11-02T10:04:53.317356+05:30"
            },
            {
                "permissionName": "bookings:delete",
                "module": "Bookings",
                "description": "Delete bookings",
                "id": 31,
                "createdAt": "2025-11-02T10:04:53.317356+05:30"
            },
            {
                "permissionName": "payments:write",
                "module": "Payments",
                "description": "Process payments",
                "id": 32,
                "createdAt": "2025-11-02T10:04:53.317356+05:30"
            },
            {
                "permissionName": "vehicles:write",
                "module": "Vehicles",
                "description": "Manage vehicles",
                "id": 33,
                "createdAt": "2025-11-02T10:04:53.317356+05:30"
            },
            {
                "permissionName": "users:write",
                "module": "Users",
                "description": "Manage users",
                "id": 34,
                "createdAt": "2025-11-02T10:04:53.317356+05:30"
            }
            ]
        8. Update Permission:

            Request body:

                {
                    "permissionName": "bookings:write",
                    "module": "Bookings",
                    "description": "also Create and update booking"
                }
            	
            Response body
            {
            "permissionName": "bookings:write",
            "module": "Bookings",
            "description": "also Create and update booking",
            "id": 30,
            "createdAt": "2025-11-02T10:04:53.317356+05:30"
            }

        9. Delete Permission

            Method	Endpoint	Auth	Description
            DELETE	/rbac/permissions/{permission_id}	✅ Yes (Admin Only)	Delete a permission

            Request URL
            http://127.0.0.1:8000/rbac/permissions/35

                
            Response body
            {
            "message": "Permission 'bookings:alter' deleted successfully"
            }

        10. Assign Permission to Role

            Method	Endpoint	Auth	Description
            POST	/rbac/role-permissions	✅ Yes (Admin Only)	Assign permission to a role

            request Body

            {
            "roleId": 4,
            "permissionId": 30
            }

            	
            Response body
            {
            "id": 51,
            "roleId": 4,
            "permissionId": 30,
            "createdByAdminId": 1,
            "createdAt": "2025-11-02T12:08:56.449103+05:30"
            }

        11. Remove Permission from Role

            Method	Endpoint	Auth	Description
            DELETE	/rbac/role-permissions	✅ Yes (Admin Only)	Remove permission from a role

            Request Body:

            {
            "roleId": 3,
            "permissionId": 30
            }

            Response body:

            {
            "detail": "Permission not assigned to this role"
            }


3. Admin Management

    1. List Staff Members
        Method	Endpoint	Auth	Description
        GET	/admin/staff	✅ Yes (Admin Only)	Get list of all staff/admin accounts

        Request:

        http://127.0.0.1:8000/admin/staff
        
        Response:

        [
            {
                "adminName": "CRS Admin",
                "email": "admin@gmail.com",
                "phone": "9999999999",
                "id": 1,
                "roleId": 1,
                "status": "active",
                "lastLoginAt": "2025-11-02T11:44:22.565156+05:30",
                "createdAt": "2025-10-29T11:30:24.395389+05:30",
                "updatedAt": "2025-11-02T11:44:22.319414+05:30"
            }
        ]



    2. Register New Staff Member

        Method	Endpoint	Auth	Description
        POST	/admin/staff	✅ Yes (Admin Only)	Create new admin/staff account

        Request Body

        {
        "adminName": "admin2",
        "email": "admin2@gmail.com",
        "phone": "9000000002",
        "password": "admin002",
        "roleId": 4
        }
        	
        Response body
        {
        "message": "Staff registered successfully",
        "staffId": 2,
        "email": "admin2@gmail.com"
        }

4. Vehicle Management

    1. Create Vehicle

        Method	Endpoint	Auth	Description
        POST	/vehicles/	✅ Yes (Admin Only)	Create a new vehicle listing

        Request Body

        {
        "carId": "FORT-2024-001",
        "name": "Toyota Fortuner",
        "brand": "Toyota",
        "model": "Fortuner 2.8 4x2 AT",
        "modelYear": 2024,
        "category": "SUV",
        "fuelType": "diesel",
        "transmission": "automatic",
        "seatingCapacity": 7,
        "color": "Pearl White",
        "licensePlate": "TN01AB1234",
        "pricePerDay": 3500.00,
        "pricePerHour": 500.00,
        "depositable": 5000.00,
        "mileage": 12.5,
        "location": "Chennai",
        "available": true,
        "description": "Spacious 7-seater SUV perfect for family trips",
        "images": [
            "https://example.com/fortuner-front.jpg",
            "https://example.com/fortuner-side.jpg"
        ]
        }

            
        Response body
        {
        "carId": "FORT-2024-001",
        "gpsDeviceId": null,
        "name": "Toyota Fortuner",
        "brand": "Toyota",
        "model": "Fortuner 2.8 4x2 AT",
        "modelYear": 2024,
        "category": "SUV",
        "pricePerDay": "3500.00",
        "pricePerHour": "500.00",
        "currency": "INR",
        "shortDescription": null,
        "fullDescription": null,
        "whyChooseText": null,
        "location": "Chennai",
        "id": 2,
        "rating": "0.00",
        "totalReviews": 0,
        "availability": true,
        "maintenance": false,
        "createdAt": "2025-11-02T12:25:11.679154+05:30",
        "lastModified": "2025-11-02T12:25:11.679154+05:30"
        }

        2️. List Vehicles

        Method	Endpoint	Auth	Description
        GET	/vehicles/	❌ No	Get paginated list of vehicles with filters
        Query Parameters:

        Parameter	Type	Required	Description	Example
        page	integer	❌ No	Page number (default: 1)	1
        page_size	integer	❌ No	Items per page (default: 10, max: 100)	20
        category	string	❌ No	Filter by category	suv
        fuel_type	string	❌ No	Filter by fuel type	diesel
        transmission	string	❌ No	Filter by transmission	automatic
        seating_capacity	integer	❌ No	Filter by seats	7
        available	boolean	❌ No	Filter by availability	true
        min_price	decimal	❌ No	Minimum daily rate	2000.00
        max_price	decimal	❌ No	Maximum daily rate	5000.00
        search	string	❌ No	Search by name, brand, model	fortuner

            
        Request Url:
        http://127.0.0.1:8000/vehicles/?page=1&page_size=10&sort_by=relevance


        Response body
        {
        "total": 2,
        "page": 1,
        "page_size": 10,
        "total_pages": 1,
        "vehicles": [
            {
            "carId": "FORT-2024-001",
            "gpsDeviceId": null,
            "name": "Toyota Fortuner",
            "brand": "Toyota",
            "model": "Fortuner 2.8 4x2 AT",
            "modelYear": 2024,
            "category": "SUV",
            "pricePerDay": "3500.00",
            "pricePerHour": "500.00",
            "currency": "INR",
            "shortDescription": null,
            "fullDescription": null,
            "whyChooseText": null,
            "location": "Chennai",
            "id": 2,
            "rating": "0.00",
            "totalReviews": 0,
            "availability": true,
            "maintenance": false,
            "createdAt": "2025-11-02T12:25:11.679154+05:30",
            "lastModified": "2025-11-02T12:25:11.679154+05:30"
            },
            {
            "carId": "TYT-FOR-2024-001",
            "gpsDeviceId": "GPS-TYT-001",
            "name": "Toyota Fortuner 2024",
            "brand": "Toyota",
            "model": "Fortuner",
            "modelYear": 2024,
            "category": "SUV",
            "pricePerDay": "5000.00",
            "pricePerHour": "500.00",
            "currency": "INR",
            "shortDescription": "Premium 7-seater SUV with powerful diesel engine",
            "fullDescription": "The Toyota Fortuner is a premium SUV that combines style, comfort, and performance. Perfect for family trips and long drives.",
            "whyChooseText": "Spacious interiors, best-in-class safety, and proven reliability",
            "location": "Chennai",
            "id": 1,
            "rating": "0.00",
            "totalReviews": 0,
            "availability": true,
            "maintenance": false,
            "createdAt": "2025-10-29T14:29:22.530488+05:30",
            "lastModified": "2025-10-29T14:29:22.530488+05:30"
            }
        ]
        }

        3. Get Filter Options

        Method	Endpoint	Auth	Description
        GET	/vehicles/filter-options	❌ No	Get available filter values for vehicles

        Request URL
        http://127.0.0.1:8000/vehicles/filter-options

            
        Response body

        {
        "brands": [
            "Toyota"
        ],
        "categories": [
            "SUV"
        ],
        "locations": [
            "Chennai"
        ],
        "fuel_types": [
            "Diesel"
        ],
        "gearboxes": [
            "Automatic"
        ],
        "seaters": [
            7
        ],
        "price_range": {
            "min": 3500,
            "max": 5000
        }
        }

        4. Get All Testimonials

            Method	Endpoint	Auth	Description
            GET	/vehicles/testimonials	❌ No	Get all approved testimonials across all vehicles

        Request URL
        http://127.0.0.1:8000/vehicles/testimonials

            
        Response body
        [
        {
            "testimonialText": "Amazing SUV for our family trip to Ooty. Very comfortable and powerful!",
            "testimonialAuthor": "Rajesh Kumar",
            "testimonialLocation": "Chennai",
            "rating": "4.80",
            "id": 1,
            "vehicleId": 1,
            "createdAt": "2025-10-29T14:31:10.581205+05:30"
        }
        ]

        5. Create Testimonial

        Method	Endpoint	Auth	Description
        POST	/vehicles/testimonials	✅ Yes (User/Admin)	Submit a testimonial for a vehicle

        	
        Request Body:

        {
        "testimonialText": "Too cool",
        "testimonialAuthor": "Pat",
        "testimonialLocation": "AUS",
        "rating": 4.75,
        "vehicleId": 2
        }

        Response body
        Download
        {
        "testimonialText": "Too cool",
        "testimonialAuthor": "Pat",
        "testimonialLocation": "AUS",
        "rating": "4.75",
        "id": 3,
        "vehicleId": 2,
        "createdAt": "2025-11-02T12:33:51.459299+05:30"
        }

        6. Get Testimonial
        Method	Endpoint	Auth	Description
        GET	/vehicles/testimonials/{testimonial_id}	❌ No	Get single testimonial details

        Request Url:
        GET /vehicles/testimonials/12

            
        Response body
        {
        "testimonialText": "Too cool",
        "testimonialAuthor": "Pat",
        "testimonialLocation": "AUS",
        "rating": "4.75",
        "id": 3,
        "vehicleId": 2,
        "createdAt": "2025-11-02T12:33:51.459299+05:30"
        }

        7. Update Testimonial
        Method	Endpoint	Auth	Description
        PUT	/vehicles/testimonials/{testimonial_id}	✅ Yes (Admin Only)	Update/approve testimonial

        Request Body:
        {
        "testimonialText": "Too cool",
        "testimonialAuthor": "Pat Cummins",
        "testimonialLocation": "AUS",
        "rating": "4.75",
        "vehicleId": 2
        }

            
        Response body
        {
        "testimonialText": "Too cool",
        "testimonialAuthor": "Pat Cummins",
        "testimonialLocation": "AUS",
        "rating": "4.75",
        "id": 3,
        "vehicleId": 2,
        "createdAt": "2025-11-02T12:33:51.459299+05:30"
        }

        8. Delete Testimonial

        Method	Endpoint	Auth	Description
        DELETE	/vehicles/testimonials/{testimonial_id}	✅ Yes (Admin Only)	Delete a testimonial

        Request URL
        http://127.0.0.1:8000/vehicles/testimonials/4

        Response:

        {
        "message": "Testimonial by 'Pat Cummins' for 'Toyota Fortuner' deleted successfully"
        }

        9.  Create Vehicle Specification
        Method	Endpoint	Auth	Description
        POST	/vehicles/specifications	✅ Yes (Admin Only)	Add technical specifications to a vehicle

        request Body

        {
        "seater": 7,
        "gearbox": "Automatic",
        "engine": "2.8L 4-cylinder Turbo Diesel",
        "engineCapacity": "2755 cc",
        "driveType": "4WD",
        "fuelType": "Diesel",
        "exteriorColor": "Pearl White",
        "interior": "Dual-tone Black & Brown Leather",
        "mainImage": "https://example.com/images/fortuner2024_main.jpg",
        "interiorImage": "https://example.com/images/fortuner2024_interior.jpg",
        "sideImage": "https://example.com/images/fortuner2024_side.jpg",
        "model3D_url": "https://example.com/models/fortuner2024.glb",
        "model3D_fileSize": 52300,
        "model3D_format": "glb",
        "vehicleId": 2
        }
            
        Response body
        Download
        {
        "seater": 7,
        "gearbox": "Automatic",
        "engine": "2.8L 4-cylinder Turbo Diesel",
        "engineCapacity": "2755 cc",
        "driveType": "4WD",
        "fuelType": "Diesel",
        "exteriorColor": "Pearl White",
        "interior": "Dual-tone Black & Brown Leather",
        "mainImage": "https://example.com/images/fortuner2024_main.jpg",
        "interiorImage": "https://example.com/images/fortuner2024_interior.jpg",
        "sideImage": "https://example.com/images/fortuner2024_side.jpg",
        "model3D_url": "https://example.com/models/fortuner2024.glb",
        "model3D_fileSize": 52300,
        "model3D_format": "glb",
        "id": 2,
        "vehicleId": 2,
        "model3D_uploadedAt": null,
        "lastModified": "2025-11-02T12:53:52.054828+05:30"
        }

        10. Create Vehicle Features
        Method	Endpoint	Auth	Description
        POST	/vehicles/features	✅ Yes (Admin Only)	Add features to a vehicle

        Request Body:

        {
        "keyFeatures": [
            "2.8L Turbo Diesel Engine",
            "4WD with Active Traction Control",
            "8-Inch Touchscreen Infotainment System",
            "LED Projector Headlamps with DRLs",
            "7-Seater Premium Cabin"
        ],
        "luxuryFeatures": [
            "Dual-Zone Automatic Climate Control",
            "Ventilated Front Seats",
            "Leather Upholstery with Contrast Stitching",
            "Ambient Cabin Lighting",
            "Power Tailgate with Kick Sensor"
        ],
        "safetyFeatures": [
            "7 Airbags including Driver Knee Airbag",
            "Vehicle Stability Control (VSC)",
            "Hill-Start Assist and Downhill Assist Control",
            "ABS with EBD and Brake Assist",
            "Rear Parking Sensors with Reverse Camera"
        ],
        "rating": {
            "performance": 4.8,
            "comfort": 4.7,
            "safety": 4.9
        },
        "vehicleId": 2
        }


            
        Response body
        {
        "keyFeatures": [
            "2.8L Turbo Diesel Engine",
            "4WD with Active Traction Control",
            "8-Inch Touchscreen Infotainment System",
            "LED Projector Headlamps with DRLs",
            "7-Seater Premium Cabin"
        ],
        "luxuryFeatures": [
            "Dual-Zone Automatic Climate Control",
            "Ventilated Front Seats",
            "Leather Upholstery with Contrast Stitching",
            "Ambient Cabin Lighting",
            "Power Tailgate with Kick Sensor"
        ],
        "safetyFeatures": [
            "7 Airbags including Driver Knee Airbag",
            "Vehicle Stability Control (VSC)",
            "Hill-Start Assist and Downhill Assist Control",
            "ABS with EBD and Brake Assist",
            "Rear Parking Sensors with Reverse Camera"
        ],
        "rating": {
            "performance": 4.8,
            "comfort": 4.7,
            "safety": 4.9
        },
        "id": 2,
        "vehicleId": 2,
        "lastModified": "2025-11-02T12:55:18.442364+05:30"
        }

        11.  Get Vehicle Details
        Method	Endpoint	Auth	Description
        GET	/vehicles/{vehicle_id}	❌ No	Get detailed vehicle information
        Path Parameters:

        Parameter	Type	Required	Description
        vehicle_id	integer	✅ Yes	Vehicle ID

            
        Response body
        Download
        {
        "carId": "FORT-2024-001",
        "gpsDeviceId": null,
        "name": "Toyota Fortuner",
        "brand": "Toyota",
        "model": "Fortuner 2.8 4x2 AT",
        "modelYear": 2024,
        "category": "SUV",
        "pricePerDay": "3500.00",
        "pricePerHour": "500.00",
        "currency": "INR",
        "shortDescription": null,
        "fullDescription": null,
        "whyChooseText": null,
        "location": "Chennai",
        "id": 2,
        "rating": "0.00",
        "totalReviews": 0,
        "availability": true,
        "maintenance": false,
        "createdAt": "2025-11-02T12:25:11.679154+05:30",
        "lastModified": "2025-11-02T12:25:11.679154+05:30",
        "specifications": {
            "seater": 7,
            "gearbox": "Automatic",
            "engine": "2.8L 4-cylinder Turbo Diesel",
            "engineCapacity": "2755 cc",
            "driveType": "4WD",
            "fuelType": "Diesel",
            "exteriorColor": "Pearl White",
            "interior": "Dual-tone Black & Brown Leather",
            "mainImage": "https://example.com/images/fortuner2024_main.jpg",
            "interiorImage": "https://example.com/images/fortuner2024_interior.jpg",
            "sideImage": "https://example.com/images/fortuner2024_side.jpg",
            "model3D_url": "https://example.com/models/fortuner2024.glb",
            "model3D_fileSize": 52300,
            "model3D_format": "glb",
            "id": 2,
            "vehicleId": 2,
            "model3D_uploadedAt": null,
            "lastModified": "2025-11-02T12:53:52.054828+05:30"
        },
        "features": {
            "keyFeatures": [
            "2.8L Turbo Diesel Engine",
            "4WD with Active Traction Control",
            "8-Inch Touchscreen Infotainment System",
            "LED Projector Headlamps with DRLs",
            "7-Seater Premium Cabin"
            ],
            "luxuryFeatures": [
            "Dual-Zone Automatic Climate Control",
            "Ventilated Front Seats",
            "Leather Upholstery with Contrast Stitching",
            "Ambient Cabin Lighting",
            "Power Tailgate with Kick Sensor"
            ],
            "safetyFeatures": [
            "7 Airbags including Driver Knee Airbag",
            "Vehicle Stability Control (VSC)",
            "Hill-Start Assist and Downhill Assist Control",
            "ABS with EBD and Brake Assist",
            "Rear Parking Sensors with Reverse Camera"
            ],
            "rating": {
            "performance": 4.8,
            "comfort": 4.7,
            "safety": 4.9
            },
            "id": 2,
            "vehicleId": 2,
            "lastModified": "2025-11-02T12:55:18.442364+05:30"
        },
        "testimonials": [
            {
            "testimonialText": "Too cool",
            "testimonialAuthor": "Pat Cummins",
            "testimonialLocation": "AUS",
            "rating": "4.75",
            "id": 3,
            "vehicleId": 2,
            "createdAt": "2025-11-02T12:33:51.459299+05:30"
            }
        ]
        }


        12.  Update Vehicle
        Method	Endpoint	Auth	Description
        PUT	/vehicles/{vehicle_id}	✅ Yes (Admin Only)	Update vehicle information

        Request Body:

        {
        "gpsDeviceId": "GPS-FORT-2024",
        "name": "Toyota Fortuner 2.8 4x2 AT",
        "category": "SUV",
        "pricePerDay": 3500.00,
        "pricePerHour": 500.00,
        "shortDescription": "Premium 7-seater SUV with powerful 2.8L diesel engine and automatic transmission.",
        "fullDescription": "The 2024 Toyota Fortuner combines rugged performance with luxury. Equipped with a 2.8L turbo diesel engine, automatic gearbox, and advanced 4x2 drivetrain, it’s ideal for both urban commutes and long road trips. Features include a premium leather interior, touchscreen infotainment system, and Toyota Safety Sense suite.",
        "whyChooseText": "Choose the Fortuner for its unmatched reliability, commanding road presence, and superior comfort for long-distance travel.",
        "availability": true,
        "maintenance": false,
        "location": "Chennai"
        }

            
        Response body
        Download
        {
        "carId": "FORT-2024-001",
        "gpsDeviceId": "GPS-FORT-2024",
        "name": "Toyota Fortuner 2.8 4x2 AT",
        "brand": "Toyota",
        "model": "Fortuner 2.8 4x2 AT",
        "modelYear": 2024,
        "category": "SUV",
        "pricePerDay": "3500.00",
        "pricePerHour": "500.00",
        "currency": "INR",
        "shortDescription": "Premium 7-seater SUV with powerful 2.8L diesel engine and automatic transmission.",
        "fullDescription": "The 2024 Toyota Fortuner combines rugged performance with luxury. Equipped with a 2.8L turbo diesel engine, automatic gearbox, and advanced 4x2 drivetrain, it’s ideal for both urban commutes and long road trips. Features include a premium leather interior, touchscreen infotainment system, and Toyota Safety Sense suite.",
        "whyChooseText": "Choose the Fortuner for its unmatched reliability, commanding road presence, and superior comfort for long-distance travel.",
        "location": "Chennai",
        "id": 2,
        "rating": "0.00",
        "totalReviews": 0,
        "availability": true,
        "maintenance": false,
        "createdAt": "2025-11-02T12:25:11.679154+05:30",
        "lastModified": "2025-11-02T13:00:51.279480+05:30"
        }

        13. Delete Vehicle
        Method	Endpoint	Auth	Description
        DELETE	/vehicles/{vehicle_id}	✅ Yes (Admin Only)	Soft delete a vehicle

        Request URL
        http://127.0.0.1:8000/vehicles/3

        Response body
        Download
        {
        "message": "Vehicle 'Hyundai Creta' deleted successfully"
        }

5. Booking Management

    1. Create Booking

    Method	Endpoint	Auth	Description
    POST	/bookings/	✅ Yes (User/Admin)	Create a new vehicle booking

    Request body

    {
    "startDate": "2025-11-05",
    "endDate": "2025-11-05",
    "startTime": "09:00:00",
    "endTime": "13:00:00",
    "pickupLocation": "Chennai Airport",
    "returnLocation": "Chennai Central Station",
    "isHourlyRate": true,
    "specialInstructions": "Need child seat and early pickup confirmation.",
    "userId": 9,
    "vehicleId": 2,
    "hours": 4,
    "days": 0,
    "baseAmount": 2000.00,
    "additionalServicesAmount": 250.00,
    "taxAmount": 225.00,
    "totalAmount": 2475.00,
    "securityDeposit": 5000.00,
    "currency": "INR",
    "assignedLicense": "TN10-2020-0045893"
    }


    Response body
    Download
    {
    "startDate": "2025-11-05",
    "endDate": "2025-11-05",
    "startTime": "09:00:00",
    "endTime": "13:00:00",
    "pickupLocation": "Chennai Airport",
    "returnLocation": "Chennai Central Station",
    "isHourlyRate": true,
    "specialInstructions": "Need child seat and early pickup confirmation.",
    "id": 6,
    "bookingId": "BK20251102132814505999",
    "userId": 9,
    "vehicleId": 2,
    "bookedDates": [
        "2025-11-05"
    ],
    "hours": 4,
    "days": 0,
    "baseAmount": "2000.00",
    "additionalServicesAmount": "250.00",
    "taxAmount": "225.00",
    "totalAmount": "2475.00",
    "securityDeposit": "5000.00",
    "currency": "INR",
    "status": "pending",
    "paymentStatus": "pending",
    "assignedLicense": "TN10-2020-0045893",
    "bookingDate": "2025-11-02T13:28:14.726449+05:30",
    "lastModified": "2025-11-02T13:28:14.726449+05:30"
    }


    Error Responses:

    Code	Description
    400 Bad Request	Invalid dates, hours, or vehicle unavailable
    403 Forbidden	Missing bookings:write scope
    409 Conflict	Vehicle already booked for selected dates

    2. List Bookings
    Method	Endpoint	Auth	Description
    GET	/bookings/	✅ Yes (User/Admin)	List bookings (users see own, admins see all)

    Request URL
    http://127.0.0.1:8000/bookings/?page=1&page_size=10

    Response body
    Download
    {
    "total": 1,
    "page": 1,
    "page_size": 10,
    "total_pages": 1,
    "bookings": [
        {
        "startDate": "2025-11-05",
        "endDate": "2025-11-05",
        "startTime": "09:00:00",
        "endTime": "13:00:00",
        "pickupLocation": "Chennai Airport",
        "returnLocation": "Chennai Central Station",
        "isHourlyRate": true,
        "specialInstructions": "Need child seat and early pickup confirmation.",
        "id": 6,
        "bookingId": "BK20251102132814505999",
        "userId": 9,
        "vehicleId": 2,
        "bookedDates": [
            "2025-11-05"
        ],
        "hours": 4,
        "days": 0,
        "baseAmount": "2000.00",
        "additionalServicesAmount": "250.00",
        "taxAmount": "225.00",
        "totalAmount": "2475.00",
        "securityDeposit": "5000.00",
        "currency": "INR",
        "status": "pending",
        "paymentStatus": "pending",
        "assignedLicense": "TN10-2020-0045893",
        "bookingDate": "2025-11-02T13:28:14.726449+05:30",
        "lastModified": "2025-11-02T13:28:14.726449+05:30"
        }
    ]
    }

    Query Parameters:

    Parameter	Type	Required	Description	Example
    page	integer	❌ No	Page number (default: 1)	1
    page_size	integer	❌ No	Items per page (default: 10, max: 100)	10
    status	string	❌ No	Filter by status	confirmed
    payment_status	string	❌ No	Filter by payment status	paid
    user_id	integer	❌ No	Filter by user (admin only)	1
    vehicle_id	integer	❌ No	Filter by vehicle	1
    Status Values:

    pending - Awaiting payment
    confirmed - Payment confirmed
    in_progress - Vehicle picked up
    completed - Vehicle returned
    cancelled - Booking cancelled
    Payment Status Values:

    pending - Awaiting payment
    paid - Payment completed
    refunded - Amount refunded

    3. Get My Bookings
    Method	Endpoint	Auth	Description
    GET	/bookings/my-bookings	✅ Yes (User Only)	Get current user's bookings

    Request:

    GET /bookings/my-bookings?page=1&page_size=10&status=confirmed
    Authorization: Bearer <user_token>

    4.  Get Booking
    Method	Endpoint	Auth	Description
    GET	/bookings/{booking_id}	✅ Yes (User/Admin)	Get booking details

    Path Parameters:

    Parameter	Type	Required	Description
    booking_id	integer	✅ Yes	Booking ID

    Request:

    GET /bookings/5
    Authorization: Bearer <access_token>

    5. Update Booking
    Method	Endpoint	Auth	Description
    PUT	/bookings/{booking_id}	✅ Yes (User/Admin)	Update booking details

    Path Parameters:

    Parameter	Type	Required	Description
    booking_id	integer	✅ Yes	Booking ID

    Request Body:

    {
    "pickupLocation": "Chennai Central Railway Station",
    "specialInstructions": "Need GPS navigation system"
    }

    Response:

    {
    "id": 5,
    "bookingId": "BK202511051234567ABC",
    "pickupLocation": "Chennai Central Railway Station",
    "specialInstructions": "Need GPS navigation system",
    "lastModified": "2025-11-02T14:15:00.000000+05:30"
    }

    6. Delete Booking
    Method	Endpoint	Auth	Description
    DELETE	/bookings/{booking_id}	✅ Yes (User/Admin)	Cancel booking
    Request Headers:

    Code
    Authorization: Bearer <access_token>
    Path Parameters:

    Parameter	Type	Required	Description
    booking_id	integer	✅ Yes	Booking ID
    Example Request:

    bash
    DELETE /bookings/5
    Authorization: Bearer <access_token>
    Response:

    JSON
    {
    "message": "Booking cancelled successfully",
    "bookingId": "BK202511051234567ABC",
    "refundAmount": "8580.00"
    }

    7.  Mark Booking Pickup
    Method	Endpoint	Auth	Description
    PATCH	/bookings/{booking_id}/pickup	✅ Yes (Admin Only)	Mark booking as picked up

    Path Parameters:

    Parameter	Type	Required	Description
    booking_id	string	✅ Yes	Booking ID (e.g., BK202511051234567ABC)
        
    Response body
    Download
    {
    "startDate": "2025-11-05",
    "endDate": "2025-11-05",
    "startTime": "09:00:00",
    "endTime": "13:00:00",
    "pickupLocation": "Chennai MGR",
    "returnLocation": "Chennai Central Station",
    "isHourlyRate": true,
    "specialInstructions": "Need child seat and early pickup confirmation.",
    "id": 6,
    "bookingId": "BK20251102132814505999",
    "userId": 9,
    "vehicleId": 2,
    "bookedDates": [
        "2025-11-05"
    ],
    "hours": 4,
    "days": 0,
    "baseAmount": "2000.00",
    "additionalServicesAmount": "250.00",
    "taxAmount": "225.00",
    "totalAmount": "2475.00",
    "securityDeposit": "5000.00",
    "currency": "INR",
    "status": "in_progress",
    "paymentStatus": "paid",
    "assignedLicense": "TN10-2020-0045893",
    "bookingDate": "2025-11-02T13:28:14.726449+05:30",
    "lastModified": "2025-11-02T14:53:58.318685+05:30"
    }

    8. Mark Booking Return
    Method	Endpoint	Auth	Description
    PATCH	/bookings/{booking_id}/return	✅ Yes (Admin Only)	Mark booking as returned

    Path Parameters:

    Parameter	Type	Required	Description
    booking_id	string	✅ Yes	Booking ID

    Example Request:

    bash
    PATCH /bookings/BK202511051234567ABC/return
    Authorization: Bearer <admin_token>
        
    Response body
    Download
    {
    "startDate": "2025-11-05",
    "endDate": "2025-11-05",
    "startTime": "09:00:00",
    "endTime": "13:00:00",
    "pickupLocation": "Chennai MGR",
    "returnLocation": "Chennai Central Station",
    "isHourlyRate": true,
    "specialInstructions": "Need child seat and early pickup confirmation.",
    "id": 6,
    "bookingId": "BK20251102132814505999",
    "userId": 9,
    "vehicleId": 2,
    "bookedDates": [
        "2025-11-05"
    ],
    "hours": 4,
    "days": 0,
    "baseAmount": "2000.00",
    "additionalServicesAmount": "250.00",
    "taxAmount": "225.00",
    "totalAmount": "2475.00",
    "securityDeposit": "5000.00",
    "currency": "INR",
    "status": "completed",
    "paymentStatus": "paid",
    "assignedLicense": "TN10-2020-0045893",
    "bookingDate": "2025-11-02T13:28:14.726449+05:30",
    "lastModified": "2025-11-02T14:58:47.477989+05:30"
    }

    9. Get Overdue Bookings
    Method	Endpoint	Auth	Description
    GET	/bookings/admin/overdue	✅ Yes (Admin Only)	Get all overdue bookings

        
    Response body
    [
    {
        "startDate": "2025-10-26",
        "endDate": "2025-10-29",
        "startTime": "09:00:00",
        "endTime": "18:00:00",
        "pickupLocation": "Chennai Airport",
        "returnLocation": "Chennai Airport",
        "isHourlyRate": false,
        "specialInstructions": "Test overdue booking",
        "id": 7,
        "bookingId": "BK20251029120000001",
        "userId": 9,
        "vehicleId": 2,
        "bookedDates": [
        "2025-10-26",
        "2025-10-27",
        "2025-10-28",
        "2025-10-29"
        ],
        "hours": 0,
        "days": 3,
        "baseAmount": "7500.00",
        "additionalServicesAmount": "300.00",
        "taxAmount": "780.00",
        "totalAmount": "8580.00",
        "securityDeposit": "2000.00",
        "currency": "INR",
        "status": "in_progress",
        "paymentStatus": "paid",
        "assignedLicense": "TN01CD5678",
        "bookingDate": "2025-10-28T15:32:49.453298+05:30",
        "lastModified": "2025-10-28T15:32:49.453298+05:30"
    }
    ]


    10. Calculate Late Fee
    Method	Endpoint	Auth	Description
    GET	/bookings/{booking_id}/late-fee	✅ Yes (Admin Only)	Calculate late fee for a booking

    Path Parameters:

    Parameter	Type	Required	Description
    booking_id	string	✅ Yes	Booking ID

    Request URL
    http://127.0.0.1:8000/bookings/BK20251029120000001/late-fee

        
    Response body
    Download
    {
    "bookingId": "BK20251029120000001",
    "status": "in_progress",
    "endDate": "2025-10-29",
    "endTime": null,
    "lateFee": 4000,
    "currency": "INR"
    }


    11. Extend Booking
    Method	Endpoint	Auth	Description
    POST	/bookings/extend	✅ Yes (User/Admin)	Extend booking end date

    Request Body:

    {
    "bookingId": "BK20251102110644EXT",
    "previousEndDate": "2025-11-12",
    "previousEndTime": "18:00:00",
    "newEndDate": "2025-11-13",
    "newEndTime": "18:00:00",
    "additionalDays": 3,
    "additionalHours": 0,
    "additionalCost": 7500.00
    }


        
    Response body
    Download
    {
    "previousEndDate": "2025-11-12",
    "previousEndTime": "18:00:00",
    "newEndDate": "2025-11-13",
    "newEndTime": "18:00:00",
    "additionalDays": 3,
    "additionalHours": 0,
    "additionalCost": "7500.00",
    "id": 1,
    "bookingId": "BK20251102110644EXT",
    "extendedAt": "2025-11-02T17:17:00.332937+05:30"
    }

    12. Reschedule Booking
    Method	Endpoint	Auth	Description
    POST	/bookings/reschedule	✅ Yes (User/Admin)	Reschedule booking dates

    Request Body

    {
    "bookingId": "BK20251102110644RSC",
    "previousStartDate": "2025-11-05",
    "previousEndDate": "2025-11-05",
    "previousStartTime": "10:00:00",
    "previousEndTime": "14:00:00",
    "newStartDate": "2025-11-06",
    "newEndDate": "2025-11-06",
    "newStartTime": "12:00:00",
    "newEndTime": "16:00:00",
    "priceDifference": 0
    }

        
    Response body
    Download
    {
    "previousStartDate": "2025-11-05",
    "previousEndDate": "2025-11-05",
    "previousStartTime": "10:00:00",
    "previousEndTime": "14:00:00",
    "newStartDate": "2025-11-06",
    "newEndDate": "2025-11-06",
    "newStartTime": "12:00:00",
    "newEndTime": "16:00:00",
    "priceDifference": "0.00",
    "id": 1,
    "bookingId": "BK20251102110644RSC",
    "rescheduledAt": "2025-11-02T17:21:48.368471+05:30"
    }

    13. Change Booking Car
    Method	Endpoint	Auth	Description
    POST	/bookings/car-change	✅ Yes (User/Admin)	Change vehicle for a booking

    Request Body

    {
    "bookingId": "BK20251102110644CAR",
    "previousCarId": 2,
    "newCarId": 1,
    "priceDifference": 500.00,
    "reason": "Original vehicle under maintenance"
    }
        
    Response body
    Download
    {
    "previousCarId": 2,
    "newCarId": 1,
    "priceDifference": "500.00",
    "reason": "Original vehicle under maintenance",
    "id": 1,
    "bookingId": "BK20251102110644CAR",
    "changedAt": "2025-11-02T17:22:44.214971+05:30"
    }

    14. Cancel Booking With Fee
    Method	Endpoint	Auth	Description
    POST	/bookings/cancel	✅ Yes (User/Admin)	Cancel booking with refund calculation

    Request Body:

    {
    "bookingId": "BK20251102110644RSC",
    "cancellationReason": "Change of travel plans",
    "cancellationComments": "Customer requested to cancel due to last-minute schedule change.",
    "cancellationFee": 500.00,
    "refundAmount": 1865.00
    }

	
    Response body
    Download
    {
    "cancellationReason": "Change of travel plans",
    "cancellationComments": "Customer requested to cancel due to last-minute schedule change.",
    "cancellationFee": "500.00",
    "refundAmount": "1865.00",
    "id": 1,
    "bookingId": "BK20251102110644RSC",
    "cancelledAt": "2025-11-02T18:21:20.970018+05:30"
    }

    15. Get Booking History
    Method	Endpoint	Auth	Description
    GET	/bookings/{booking_id}/history	✅ Yes (User/Admin)	Get booking change history

    Request :

    Path Parameters:

    Parameter	Type	Required	Description
    booking_id	string	✅ Yes	Booking ID

    Request URL
    http://127.0.0.1:8000/bookings/BK20251102110644RSC/history

        
    Response body
    Download
    {
    "bookingId": "BK20251102110644RSC",
    "totalRecords": 2,
    "history": [
        {
        "id": 21,
        "bookingId": "BK20251102110644RSC",
        "action": "cancel",
        "details": "Booking cancelled. Reason: Change of travel plans",
        "performedBy": 9,
        "performedByName": "james bond",
        "performedByType": "user",
        "timestamp": "2025-11-02T18:21:20.970018+05:30"
        },
        {
        "id": 19,
        "bookingId": "BK20251102110644RSC",
        "action": "reschedule",
        "details": "Booking rescheduled to 2025-11-06 12:00:00 - 2025-11-06 16:00:00",
        "performedBy": 9,
        "performedByName": "james bond",
        "performedByType": "user",
        "timestamp": "2025-11-02T17:21:48.368471+05:30"
        }
    ]
    }

6. Backup & Restore Management

    1. Create Backup
    Method	Endpoint	Auth	Description
    POST	/backups/	✅ Yes (Admin Only)	Create a new database backup

    Request Body:

    {
    "backupType": "postgres",
    "tables": [
        "test_backup"
    ],
    "notes": "t"
    }

        
    Response body
    Download
    {
    "id": "690758283e56d4c52eb713c1",
    "operationId": "BKUP-20251102131000",
    "backupType": "postgres",
    "status": "completed",
    "url": "https://github.com/MANOVIGNESH-S/car-rental-backups/blob/main/postgres_backup_20251102_131001.sql",
    "filePath": "postgres_backup_20251102_131001.sql",
    "size": 2662,
    "tables": [
        "test_backup"
    ],
    "performedBy": 1,
    "startedAt": "2025-11-02T13:10:00.933000",
    "completedAt": "2025-11-02T13:10:03.161000",
    "errorMessage": null,
    "notes": "t"
    }

    2. List Backups
    Method	Endpoint	Auth	Description
    GET	/backups/	✅ Yes (Admin Only)	List all backups with filters

    3. Get Backup Details
    Method	Endpoint	Auth	Description
    GET	/backups/{backup_id}	✅ Yes (Admin Only)	Get detailed backup information

    Path Parameters:

    Parameter	Type	Required	Description
    backup_id	string	✅ Yes	Backup ID (e.g., BKP20251102130557ABC)

    4. Delete Backup
    Method	Endpoint	Auth	Description
    DELETE	/backups/{backup_id}	✅ Yes (Admin Only)	Delete a backup file

    5. Restore Backup
    Method	Endpoint	Auth	Description
    POST	/backups/restore	✅ Yes (Admin Only)	Restore database from backup

    Restore Types:

    Type	Description
    full	Complete database + schema + data + files
    data_only	Only data (assumes schema exists)
    schema_only	Only schema (no data)

    Request Body:

    {
    "backupId": "690758283e56d4c52eb713c1",
    "restoreType": "postgres",
    "notes": "test"
    }

        
    Response body
    Download
    {
    "id": "690758773e56d4c52eb713c2",
    "operationId": "REST-20251102131119",
    "backupType": "postgres",
    "status": "completed",
    "sourceBackupId": "690758283e56d4c52eb713c1",
    "sourceUrl": "https://github.com/MANOVIGNESH-S/car-rental-backups/blob/main/postgres_backup_20251102_131001.sql",
    "performedBy": 1,
    "startedAt": "2025-11-02T13:11:19.358000",
    "completedAt": "2025-11-02T13:11:20.549000",
    "errorMessage": null,
    "notes": "test"
    }

7. Payment Processing

    1. POST payments/

    {
    "amount": 4475,
    "currency": "INR",
    "paymentMethod": "UPI",
    "paymentGateway": "razor",
    "bookingId": "BK20251105172140B00507",
    "userId": 10,
    "merchantTransactionId": "txn123"
    }
            
    Response body
    Download
    {
    "amount": "4475.0",
    "currency": "INR",
    "paymentMethod": "UPI",
    "paymentGateway": "razor",
    "id": 10,
    "paymentId": "PAY20251109171403AF8E6C",
    "bookingId": "BK20251105172140B00507",
    "userId": 10,
    "paymentStatus": "pending",
    "transactionId": null,
    "merchantTransactionId": "txn123",
    "paymentDate": null,
    "refundAmount": "0.0",
    "refundDate": null,
    "refundReason": null,
    "createdAt": "2025-11-09T17:14:03.584372+05:30",
    "updatedAt": "2025-11-09T17:14:03.584372+05:30"
    }

    2. GET payments/

    Request URL
    http://127.0.0.1:8000/payments/?page=1&page_size=10

        
    Response body
    Download
    {
    "total": 2,
    "page": 1,
    "page_size": 10,
    "total_pages": 1,
    "payments": [
        {
        "amount": "4475.0",
        "currency": "INR",
        "paymentMethod": "UPI",
        "paymentGateway": "razor",
        "id": 10,
        "paymentId": "PAY20251109171403AF8E6C",
        "bookingId": "BK20251105172140B00507",
        "userId": 10,
        "paymentStatus": "pending",
        "transactionId": null,
        "merchantTransactionId": "txn123",
        "paymentDate": null,
        "refundAmount": "0.0",
        "refundDate": null,
        "refundReason": null,
        "createdAt": "2025-11-09T17:14:03.584372+05:30",
        "updatedAt": "2025-11-09T17:14:03.584372+05:30"
        }, ... ]
    }

    3. confirm payment

    POST /payments/confirm

    Request URL
    http://127.0.0.1:8000/payments/confirm

    {
    "paymentId": "PAY20251109171403AF8E6C",
    "transactionId": "txn123"
    }

        
    Response body
    Download
    {
    "amount": "4475.0",
    "currency": "INR",
    "paymentMethod": "UPI",
    "paymentGateway": "razor",
    "id": 10,
    "paymentId": "PAY20251109171403AF8E6C",
    "bookingId": "BK20251105172140B00507",
    "userId": 10,
    "paymentStatus": "paid",
    "transactionId": "txn123",
    "merchantTransactionId": "txn123",
    "paymentDate": "2025-11-09T11:49:34.626816+05:30",
    "refundAmount": "0.0",
    "refundDate": null,
    "refundReason": null,
    "createdAt": "2025-11-09T17:14:03.584372+05:30",
    "updatedAt": "2025-11-09T17:19:34.623627+05:30"
    }

8. Offers and Promotions

    1. Create Offer

    POST /offers/

    Request body

    {
    "code": "NEWYEAR25",
    "icon": "https://cdn.example.com/icons/newyear.png",
    "title": "New Year Offer",
    "description": "Get ₹250 off on bookings above ₹1000 during our New Year celebration.",
    "badgeText": "Limited Time!",
    "badgeColor": "#FF5733",
    "discountType": "flat",
    "discountValue": 250,
    "minBookingAmount": 1000,
    "maxDiscount": 250,
    "validFrom": "2025-12-30T00:00:00.000Z",
    "validTo": "2026-01-05T23:59:59.000Z",
    "usageLimit": 500,
    "isActive": true
    }

        
    Response body
    Download
    {
    "code": "NEWYEAR25",
    "icon": "https://cdn.example.com/icons/newyear.png",
    "title": "New Year Offer",
    "description": "Get ₹250 off on bookings above ₹1000 during our New Year celebration.",
    "badgeText": "Limited Time!",
    "badgeColor": "#FF5733",
    "discountType": "flat",
    "discountValue": "250.00",
    "minBookingAmount": "1000.00",
    "maxDiscount": "250.00",
    "validFrom": "2025-12-30T05:30:00+05:30",
    "validTo": "2026-01-06T05:29:59+05:30",
    "usageLimit": 500,
    "isActive": true,
    "id": 3,
    "usedCount": 0,
    "createdAt": "2025-11-09T17:24:29.712555+05:30"
    }

    2. List Offer

    GET /offers/

    Request URL
    http://127.0.0.1:8000/offers/?page=1&page_size=10

        
    Response body
    Download
    {
    "total": 3,
    "page": 1,
    "page_size": 10,
    "total_pages": 1,
    "offers": [
        {
        "code": "NEWYEAR25",
        "icon": "https://cdn.example.com/icons/newyear.png",
        "title": "New Year Offer",
        "description": "Get ₹250 off on bookings above ₹1000 during our New Year celebration.",
        "badgeText": "Limited Time!",
        "badgeColor": "#FF5733",
        "discountType": "flat",
        "discountValue": "250.00",
        "minBookingAmount": "1000.00",
        "maxDiscount": "250.00",
        "validFrom": "2025-12-30T05:30:00+05:30",
        "validTo": "2026-01-06T05:29:59+05:30",
        "usageLimit": 500,
        "isActive": true,
        "id": 3,
        "usedCount": 0,
        "createdAt": "2025-11-09T17:24:29.712555+05:30"
        },..]
    }

9. Loyalty & Referrals

    1. Create Loyalty Account

    POSt loyalty/accounts/

    {
    "currentPoints": 1200,
    "totalEarned": 5000,
    "totalRedeemed": 3800,
    "membershipLevel": "gold",
    "id": 42,
    "userId": 1027,
    "memberSince": "2023-04-15T10:32:00.000Z",
    "referralCode": "REFX9K82",
    "totalReferrals": 12,
    "lastUpdated": "2025-11-09T11:57:14.243Z"
    }

10. Document Management

    1. Create Document

    POST
    /documents/{user_id}/documents

    Request Body:

    {
    "aadharNumber": "1234-5678-9012",
    "panNumber": "ABCDE1234F",
    "licenseNumber": "KA05-2020-0012345",
    "licenseExpiry": "2030-07-15",
    "userId": 1042
    }

        
    Response body
    Download
    {
    "aadharNumber": "1234-5678-9012",
    "panNumber": "ABCDE1234F",
    "licenseNumber": "KA05-2020-0012345",
    "licenseExpiry": "2030-07-15",
    "id": 6,
    "userId": 11,
    "licenseVerified": false,
    "aadharVerified": false,
    "panVerified": false,
    "lastModified": "2025-11-09T17:49:43.401659+05:30"
    }

    2. Verify Document (Admin)

    PATCH
    /documents/{user_id}/documents/verify/{document_type}

    Name	Description
    user_id *
    integer
    (path)
    User ID

    11
    document_type *
    string
    (path)
    Document type to verify

    Request URL
    http://127.0.0.1:8000/documents/11/documents/verify/license

    Response 

    {
        "licenseVerified": true
    }
