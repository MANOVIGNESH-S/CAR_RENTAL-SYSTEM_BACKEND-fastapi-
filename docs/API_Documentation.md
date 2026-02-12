# Car Rental System API API Documentation

**Version:** 1.0.0

**Generated on:** 2025-11-02 14:37:04


---
Car rental system with complete features including real-time GPS tracking
---


## `/auth/login`

### POST: Login

**Description:** Login with email/phone and password

Username can be:
- Email: user@example.com
- Phone: 9876543210

Returns access token and refresh token.

**Tags:** Authentication


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/auth/register`

### POST: Register

**Description:** Register new user

Optional: Include referral code to get linked to referrer.

Process:
1. Create user account
2. Create loyalty account with unique referral code
3. If referral code provided:
   - Validate code
   - Create referral record (status: pending)
   - Wait for first booking to award points

Example with referral:
POST /auth/register?referral_code=ABC12345

Returns:
- Success message
- User ID
- User email

**Tags:** Authentication


**Parameters:**

- `referral_code` (query) — Referral code (optional)


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/auth/refresh`

### POST: Refresh

**Description:** Refresh access token using refresh token

When access token expires, use this endpoint
to get a new access token without re-login.

**Tags:** Authentication


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/auth/logout`

### POST: Logout

**Description:** Logout from current device

Revokes the refresh token.
Access token will expire naturally.

**Tags:** Authentication


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/auth/me`

### GET: Get Me

**Description:** Get current user's profile

Returns authenticated user's information.

**Tags:** Authentication


**Responses:**

- `200` — Successful Response


---


## `/admin/staff`

### GET: List Staff

**Description:** 

**Tags:** Admin Management


**Responses:**

- `200` — Successful Response


---

### POST: Register Staff

**Description:** 

**Tags:** Admin Management


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/rbac/roles`

### GET: List Roles

**Description:** 

**Tags:** Access Control


**Responses:**

- `200` — Successful Response


---

### POST: Create Role

**Description:** 

**Tags:** Access Control


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/rbac/roles/{role_id}`

### GET: Get Role

**Description:** 

**Tags:** Access Control


**Parameters:**

- `role_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Role

**Description:** 

**Tags:** Access Control


**Parameters:**

- `role_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Role

**Description:** 

**Tags:** Access Control


**Parameters:**

- `role_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/rbac/permissions`

### POST: Create Permission

**Description:** 

**Tags:** Access Control


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### GET: List Permissions

**Description:** 

**Tags:** Access Control


**Parameters:**

- `module` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/rbac/permissions/{permission_id}`

### PUT: Update Permission

**Description:** 

**Tags:** Access Control


**Parameters:**

- `permission_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Permission

**Description:** 

**Tags:** Access Control


**Parameters:**

- `permission_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/rbac/role-permissions`

### POST: Assign Permission

**Description:** 

**Tags:** Access Control


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Remove Permission

**Description:** 

**Tags:** Access Control


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/vehicles/`

### POST: Create Vehicle

**Description:** Admin: Add new vehicle to fleet

**Tags:** Vehicle Management


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Vehicles

**Description:** Public: List vehicles with advanced filters, sorting, and pagination

**Tags:** Vehicle Management


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page

- `sort_by` (query) — Sort order

- `search` (query) — Search by brand, model, name, or carId

- `category` (query) — Filter by category

- `brand` (query) — Filter by brand

- `seater` (query) — Filter by seating capacity

- `fuel_type` (query) — Filter by fuel type

- `gearbox` (query) — Filter by transmission

- `min_price` (query) — Min price per day

- `max_price` (query) — Max price per day

- `min_rating` (query) — Min rating

- `available_only` (query) — Show only available vehicles

- `location` (query) — Filter by location


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/vehicles/filter-options`

### GET: Get Filter Options

**Description:** Public: Get available filter options dynamically

**Tags:** Vehicle Management


**Responses:**

- `200` — Successful Response


---


## `/vehicles/testimonials`

### GET: Get All Testimonials

**Description:** Public: Get all testimonials across all vehicles

**Tags:** Vehicle Management


**Responses:**

- `200` — Successful Response


---

### POST: Create Testimonial

**Description:** Admin: Add testimonial for a vehicle

**Tags:** Vehicle Management


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/vehicles/testimonials/{testimonial_id}`

### GET: Get Testimonial

**Description:** Public: Get single testimonial by ID

**Tags:** Vehicle Management


**Parameters:**

- `testimonial_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Testimonial

**Description:** Admin: Update testimonial

**Tags:** Vehicle Management


**Parameters:**

- `testimonial_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Testimonial

**Description:** Admin: Delete testimonial

**Tags:** Vehicle Management


**Parameters:**

- `testimonial_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/vehicles/specifications`

### POST: Create Vehicle Specification

**Description:** Admin: Add specifications to a vehicle

**Tags:** Vehicle Management


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/vehicles/features`

### POST: Create Vehicle Features

**Description:** Admin: Add features to a vehicle

**Tags:** Vehicle Management


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/vehicles/{vehicle_id}`

### GET: Get Vehicle Detail

**Description:** Public: Get complete vehicle details with specs, features, and testimonials

**Tags:** Vehicle Management


**Parameters:**

- `vehicle_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Vehicle

**Description:** Admin: Update vehicle details

**Tags:** Vehicle Management


**Parameters:**

- `vehicle_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Vehicle

**Description:** Admin: Delete vehicle from fleet

**Tags:** Vehicle Management


**Parameters:**

- `vehicle_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/vehicles/{vehicle_id}/testimonials`

### GET: List Vehicle Testimonials

**Description:** Public: List all testimonials for a specific vehicle

**Tags:** Vehicle Management


**Parameters:**

- `vehicle_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/vehicles/{vehicle_id}/specifications`

### PUT: Update Vehicle Specification

**Description:** Admin: Update vehicle specifications

**Tags:** Vehicle Management


**Parameters:**

- `vehicle_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/vehicles/{vehicle_id}/features`

### PUT: Update Vehicle Features

**Description:** Admin: Update vehicle features

**Tags:** Vehicle Management


**Parameters:**

- `vehicle_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/`

### POST: Create Booking

**Description:** User/Admin: Create new booking

**Supports:**
- Daily bookings (full days)
- Hourly bookings (2-12 hours on same day)
- Offer code application
- Additional license for different drivers

**Validations:**
1. Vehicle must be available
2. No booking conflicts (vehicle)
3. No user overlap (same user can't book 2 cars for same time)
   - UNLESS using different additional license (family/friend driver)
4. License must be verified
5. Hourly: min 2 hours, max 12 hours, same day only

**Examples:**

Daily booking:
```json
{
  "vehicleId": 1,
  "startDate": "2025-11-01",
  "endDate": "2025-11-03",
  "isHourlyRate": false,
  "days": 3
}
```

Hourly booking:
```json
{
  "vehicleId": 1,
  "startDate": "2025-11-01",
  "endDate": "2025-11-01",
  "startTime": "14:00:00",
  "endTime": "18:00:00",
  "isHourlyRate": true,
  "hours": 4
}
```

With additional license (family member):
```json
{
  "vehicleId": 2,
  "assignedLicense": "TN02-20220005678",
  ...
}
```

**Tags:** Booking Management


**Parameters:**

- `offer_code` (query) — Offer code to apply (optional)


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Bookings

**Description:** User/Admin: List bookings (users see only their own, admins see all)

**Tags:** Booking Management


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page

- `status` (query) — Filter by status

- `payment_status` (query) — Filter by payment status

- `user_id` (query) — Filter by user ID (admin only)

- `vehicle_id` (query) — Filter by vehicle ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/my-bookings`

### GET: Get My Bookings

**Description:** User: Get all MY bookings

**Tags:** Booking Management


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page

- `status` (query) — Filter by status


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/{booking_id}`

### GET: Get Booking

**Description:** User/Admin: Get booking details

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Booking

**Description:** User/Admin: Update booking

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Booking

**Description:** User/Admin: Cancel booking

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/{booking_id}/pickup`

### PATCH: Mark Booking Pickup

**Description:** Admin: Mark booking as picked up

Changes status: confirmed → in_progress

Called when:
- Customer arrives to pick up vehicle
- Admin verifies:
  - License validity
  - Payment confirmation
  - Vehicle condition
  - Collect security deposit

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/{booking_id}/return`

### PATCH: Mark Booking Return

**Description:** Admin: Mark booking as returned

Changes status: in_progress → completed

Called when:
- Customer returns vehicle
- Admin verifies:
  - Vehicle condition (damages?)
  - Fuel level
  - Mileage
  - Calculate late fees (if any)
  - Refund security deposit

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/admin/overdue`

### GET: Get Overdue Bookings

**Description:** Admin: Get all overdue bookings

Returns bookings where:
- Status is in_progress
- End date/time has passed

Used for:
- Sending reminders to customers
- Calculating late fees
- Tracking missing vehicles

**Tags:** Booking Management


**Responses:**

- `200` — Successful Response


---


## `/bookings/{booking_id}/late-fee`

### GET: Calculate Late Fee

**Description:** Admin: Calculate late fee for a booking

Rates:
- Hourly bookings: ₹500/hour late
- Daily bookings: ₹1000/day late

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/extend`

### POST: Extend Booking

**Description:** User/Admin: Extend booking end date

**Tags:** Booking Management


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/bookings/reschedule`

### POST: Reschedule Booking

**Description:** User/Admin: Reschedule booking dates

**Tags:** Booking Management


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/bookings/car-change`

### POST: Change Booking Car

**Description:** User/Admin: Change vehicle for a booking

**Tags:** Booking Management


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/bookings/cancel`

### POST: Cancel Booking With Fee

**Description:** User/Admin: Cancel booking with fee and refund calculation

**Tags:** Booking Management


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/bookings/{booking_id}/history`

### GET: Get Booking History

**Description:** User/Admin: Get booking change history

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/{booking_id}/status`

### PATCH: Update Booking Status

**Description:** Admin: Update booking status

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 

- `status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/{booking_id}/payment-status`

### PATCH: Update Payment Status

**Description:** Admin: Update payment status

**Tags:** Booking Management


**Parameters:**

- `booking_id` (path) — 

- `payment_status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/vehicle/{vehicle_id}/bookings`

### GET: Get Vehicle Bookings

**Description:** Admin: Get all bookings for a specific vehicle

**Tags:** Booking Management


**Parameters:**

- `vehicle_id` (path) — 

- `page` (query) — 

- `page_size` (query) — 

- `status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/bookings/user/{user_id}/bookings`

### GET: Get User Bookings

**Description:** Admin: Get all bookings for ANY user

**Tags:** Booking Management


**Parameters:**

- `user_id` (path) — 

- `page` (query) — 

- `page_size` (query) — 

- `status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/`

### POST: Create Payment

**Description:** User/Admin: Create payment record for booking

**Tags:** Payment Processing


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Payments

**Description:** User/Admin: List payments with filters and pagination

**Tags:** Payment Processing


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page

- `user_id` (query) — Filter by user ID (admin only)

- `booking_id` (query) — Filter by booking ID

- `payment_status` (query) — Filter by payment status

- `payment_gateway` (query) — Filter by payment gateway


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/my-payments`

### GET: Get My Payments

**Description:** User: Get all MY payments

**Tags:** Payment Processing


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page

- `payment_status` (query) — Filter by payment status


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/{payment_id}`

### GET: Get Payment

**Description:** User/Admin: Get payment details by ID

**Tags:** Payment Processing


**Parameters:**

- `payment_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Payment

**Description:** Admin: Update payment details

**Tags:** Payment Processing


**Parameters:**

- `payment_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/booking/{booking_id}/payment`

### GET: Get Booking Payment

**Description:** User/Admin: Get payment for a specific booking

**Tags:** Payment Processing


**Parameters:**

- `booking_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/confirm`

### POST: Confirm Payment

**Description:** Public/System: Confirm payment (gateway callback)

**Tags:** Payment Processing


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/fail`

### POST: Fail Payment

**Description:** Public/System: Mark payment as failed (gateway callback)

**Tags:** Payment Processing


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/{payment_id}/refund`

### POST: Process Refund

**Description:** Admin: Process refund for a payment

**Tags:** Payment Processing


**Parameters:**

- `payment_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/{payment_id}/status`

### PATCH: Update Payment Status

**Description:** Admin: Manually update payment status

**Tags:** Payment Processing


**Parameters:**

- `payment_id` (path) — 

- `status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/payments/statistics/overview`

### GET: Get Payment Statistics

**Description:** Admin: Get payment statistics overview

**Tags:** Payment Processing


**Responses:**

- `200` — Successful Response


---


## `/payments/user/{user_id}/payments`

### GET: Get User Payments

**Description:** Admin: Get all payments for a specific user

**Tags:** Payment Processing


**Parameters:**

- `user_id` (path) — 

- `page` (query) — Page number

- `page_size` (query) — Items per page

- `payment_status` (query) — Filter by payment status


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/users/`

### GET: List Users

**Description:** Admin: List all users with filters and pagination

Filters:
- status: active, inactive, suspended
- search: Search by name, email, or phone

**Tags:** User Management


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page

- `status` (query) — Filter by status

- `search` (query) — Search by name, email, or phone


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/users/me`

### GET: Get My Profile

**Description:** User: Get my basic profile

Shortcut for /users/{user_id} with automatic user_id detection.

**Tags:** User Management


**Responses:**

- `200` — Successful Response


---


## `/users/{user_id}`

### GET: Get User

**Description:** User/Admin: Get user details

- Users can only view their own profile
- Admins can view any user profile

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update User

**Description:** User/Admin: Update user information

Users can update:
- First name, last name, phone

Admins can additionally update:
- Account status

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Deactivate User

**Description:** User/Admin: Deactivate user account

Sets account status to 'inactive'.

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/users/{user_id}/profile`

### POST: Create Profile

**Description:** User/Admin: Create user profile

Add detailed information:
- Date of birth, gender
- Address
- Occupation, organization

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: Get Profile

**Description:** User/Admin: Get user profile

Includes profile completion percentage.

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Profile

**Description:** User/Admin: Update user profile

Profile completion percentage updates automatically.

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/users/{user_id}/preferences`

### POST: Create Preferences

**Description:** User/Admin: Create user preferences

Configure:
- Preferred address
- Email/SMS notifications
- Marketing emails

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: Get Preferences

**Description:** User/Admin: Get user preferences

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Preferences

**Description:** User/Admin: Update user preferences

**Tags:** User Management


**Parameters:**

- `user_id` (path) — User ID 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/documents/{user_id}/documents`

### POST: Create Documents

**Description:** User/Admin: Upload user documents

Required documents:
- Aadhar number (mandatory)
- Driving license number + expiry (mandatory)
- PAN number (optional)

Documents require admin verification before booking.

**Important:**
- License expiry must be in the future
- Only one document set per user

**Tags:** Document Management


**Parameters:**

- `user_id` (path) — User ID


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: Get Documents

**Description:** User/Admin: Get user documents

Shows:
- Document numbers
- Verification status for each document
- License expiry date

**Tags:** Document Management


**Parameters:**

- `user_id` (path) — User ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Documents

**Description:** User/Admin: Update user documents

Update document numbers or license expiry.

**Important:**
- If document numbers change, verification status resets
- License expiry must be in the future

**Tags:** Document Management


**Parameters:**

- `user_id` (path) — User ID


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/documents/{user_id}/documents/verify/{document_type}`

### PATCH: Verify Document

**Description:** Admin: Verify user document

Document types:
- **license**: Driving license verification
- **aadhar**: Aadhar card verification
- **pan**: PAN card verification

Verification process:
1. Check document authenticity
2. Verify expiry date (for license)
3. Mark as verified

**Note:** Cannot verify expired licenses

**Tags:** Document Management


**Parameters:**

- `user_id` (path) — User ID

- `document_type` (path) — Document type to verify


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/documents/{user_id}/documents/status`

### GET: Get Documents Verification Status

**Description:** User/Admin: Get document verification status summary

Returns:
- Individual verification status for each document
- Overall verification status
- License expiry status

**Tags:** Document Management


**Parameters:**

- `user_id` (path) — User ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/documents/{user_id}/additional-licenses`

### POST: Add Additional License

**Description:** User/Admin: Add additional license (family/friend/colleague)

Allows adding driving licenses of people authorized to drive your rental:
- **Family members**
- **Friends**
- **Colleagues**

Requirements:
- Valid license number and expiry date
- License must not be expired
- Unique phone number for each license
- Holder name and relationship type

**Important:**
- Requires admin verification before use in bookings
- License holder must be present during vehicle pickup
- Cannot add duplicate license+phone combinations

**Tags:** Document Management


**Parameters:**

- `user_id` (path) — User ID


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: Get Additional Licenses

**Description:** User/Admin: Get all additional licenses for a user

Shows verification status for each license.
Sorted by newest first.

**Tags:** Document Management


**Parameters:**

- `user_id` (path) — User ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/documents/additional-licenses/{license_id}`

### GET: Get Additional License

**Description:** User/Admin: Get specific additional license details

**Tags:** Document Management


**Parameters:**

- `license_id` (path) — License ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Additional License

**Description:** User: Update additional license

Update:
- License expiry date
- Holder name
- Relationship type
- Phone number

**Important:**
- Changing license number or phone resets verification status
- Requires re-verification by admin

**Tags:** Document Management


**Parameters:**

- `license_id` (path) — License ID


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Additional License

**Description:** User/Admin: Delete additional license

Removes the additional license from the account.
Cannot be used in future bookings after deletion.

**Tags:** Document Management


**Parameters:**

- `license_id` (path) — License ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/documents/additional-licenses/{license_id}/verify`

### PATCH: Verify Additional License

**Description:** Admin: Verify additional license

Verification checklist:
1. Check license document authenticity
2. Verify expiry date is valid (not expired)
3. Confirm holder information is accurate
4. Mark as verified

After verification:
- License can be assigned to bookings
- Holder can drive rental vehicles

**Note:** Cannot verify expired licenses

**Tags:** Document Management


**Parameters:**

- `license_id` (path) — License ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/documents/additional-licenses/{license_id}/unverify`

### PATCH: Unverify Additional License

**Description:** Admin: Unverify additional license

Removes verification status.
Use when:
- Document found to be invalid
- License has been updated and needs re-verification
- Suspicious activity detected

**Tags:** Document Management


**Parameters:**

- `license_id` (path) — License ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/accounts`

### POST: Create Loyalty Account

**Description:** User/Admin: Create loyalty account

Automatically created when user registers.
Generates unique referral code.

Initial state:
- Bronze membership
- 0 points
- Unique referral code

**Tags:** Loyalty & Referrals


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/loyalty/accounts/me`

### GET: Get My Loyalty Account

**Description:** User: Get my loyalty account

Shows:
- Current points balance
- Total earned/redeemed
- Membership level
- Referral code
- Total successful referrals

**Tags:** Loyalty & Referrals


**Responses:**

- `200` — Successful Response


---


## `/loyalty/accounts/{user_id}`

### GET: Get Loyalty Account

**Description:** User/Admin: Get loyalty account by user ID

Users can only view their own account.
Admins can view any account.

**Tags:** Loyalty & Referrals


**Parameters:**

- `user_id` (path) — User ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/accounts/code/{referral_code}`

### GET: Get Loyalty Account By Code

**Description:** Public: Get loyalty account by referral code

Used when someone clicks a referral link.
Shows referrer's basic info.

**Tags:** Loyalty & Referrals


**Parameters:**

- `referral_code` (path) — Referral code


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/accounts/me/benefits`

### GET: Get My Membership Benefits

**Description:** User: Get my current membership benefits

Returns:
- Membership level details
- Points range for current level
- Earn rate bonus percentage
- List of benefits

**Tags:** Loyalty & Referrals


**Responses:**

- `200` — Successful Response


---


## `/loyalty/points/add`

### POST: Add Points

**Description:** Admin: Add points to user account

Use cases:
- Bonus points for promotions
- Compensation for issues
- Special rewards

Automatically updates:
- Current points balance
- Total earned
- Membership level (if threshold crossed)

**Tags:** Loyalty & Referrals


**Parameters:**

- `user_id` (query) — User ID

- `points` (query) — Points to add

- `reason` (query) — Reason for adding points

- `related_id` (query) — Related booking/transaction ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/points/redeem`

### POST: Redeem Points

**Description:** User: Redeem points for discounts/rewards

Use cases:
- Apply discount on booking
- Redeem for free services
- Exchange for vouchers

Automatically updates:
- Current points balance (decreased)
- Total redeemed

**Note:** Points cannot be redeemed if insufficient balance

**Tags:** Loyalty & Referrals


**Parameters:**

- `points` (query) — Points to redeem

- `reason` (query) — Reason for redemption

- `related_id` (query) — Related booking/offer ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/points/history`

### GET: Get Points History

**Description:** User: Get my points transaction history

Shows all earned and redeemed points with:
- Transaction date
- Type (earned/redeemed)
- Points amount
- Reason
- Related booking/transaction ID

Sorted by newest first.

**Tags:** Loyalty & Referrals


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/points/history/{user_id}`

### GET: Get User Points History

**Description:** Admin: Get user's points transaction history

View complete points history for any user.

**Tags:** Loyalty & Referrals


**Parameters:**

- `user_id` (path) — User ID

- `page` (query) — Page number

- `page_size` (query) — Items per page


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/referrals`

### POST: Create Referral

**Description:** User: Send referral to friend

Creates a pending referral record.

Process:
1. User shares their referral code/link
2. Friend clicks link with email
3. Referral record created (status: pending)
4. Friend signs up → signupDate set
5. Friend makes first booking → 100 points awarded

**Requirements:**
- Referee email must not be registered yet
- Referee cannot be already referred

**Tags:** Loyalty & Referrals


**Parameters:**

- `referee_email` (query) — Email of person being referred


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/loyalty/referrals/me`

### GET: Get My Referrals

**Description:** User: Get my referral history

Shows all people I referred:
- Referee email
- Signup date (if signed up)
- First booking date (if booked)
- Points earned from referral
- Status (pending/completed)

**Tags:** Loyalty & Referrals


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/referrals/{user_id}`

### GET: Get User Referrals

**Description:** Admin: Get user's referral history

View all referrals made by a specific user.

**Tags:** Loyalty & Referrals


**Parameters:**

- `user_id` (path) — User ID

- `page` (query) — Page number

- `page_size` (query) — Items per page


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/referrals/complete-signup`

### PATCH: Complete Referral Signup

**Description:** System/Admin: Mark referral as signed up

Called automatically when referee completes registration.
Sets signupDate.

**Note:** This is typically called by the registration endpoint,
not manually by admin.

**Tags:** Loyalty & Referrals


**Parameters:**

- `referee_email` (query) — Email of person who signed up


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/referrals/complete-booking`

### PATCH: Complete Referral Booking

**Description:** System/Admin: Complete referral when referee makes first booking

Awards 100 points to referrer when:
- Referee makes their first booking
- Booking is confirmed and paid

Process:
1. Find pending referral for referee
2. Update referral status → completed
3. Set firstBookingDate
4. Award 100 points to referrer
5. Increment referrer's totalReferrals count
6. Create points transaction

**Note:** This is typically called by the booking service,
not manually by admin.

**Tags:** Loyalty & Referrals


**Parameters:**

- `referee_user_id` (query) — Referee user ID

- `booking_id` (query) — Booking ID

- `booking_amount` (query) — Booking amount


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/loyalty/statistics/overview`

### GET: Get Loyalty Statistics

**Description:** Admin: Get loyalty program statistics

Returns:
- Total loyalty accounts
- Breakdown by membership level
- Total points issued
- Total points redeemed
- Total active referrals
- Top referrers

**Tags:** Loyalty & Referrals


**Responses:**

- `200` — Successful Response


---


## `/offers/`

### POST: Create Offer

**Description:** Admin: Create new offer/promo code

Create promotional offers with:
- Unique code (e.g., SUMMER2025)
- Discount type (flat/percentage)
- Discount value
- Minimum booking amount
- Maximum discount cap (for percentage)
- Validity period
- Usage limit

Examples:
- Flat: ₹500 off on bookings above ₹5000
- Percentage: 20% off up to ₹1000

**Tags:** Offers & Promotions


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Offers

**Description:** User/Admin: List all offers

Users: See only active and valid offers
Admins: See all offers with filters

Filters (admin only):
- is_active: true/false
- discount_type: flat/percentage

**Tags:** Offers & Promotions


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page

- `is_active` (query) — Filter by active status

- `discount_type` (query) — Filter by discount type


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/active`

### GET: Get Active Offers

**Description:** Public: Get all currently active and valid offers

Returns offers that:
- Are active (isActive = true)
- Are within validity period
- Sorted by discount value (highest first)

Use this for displaying available offers to users.

**Tags:** Offers & Promotions


**Responses:**

- `200` — Successful Response


---


## `/offers/{offer_id}`

### GET: Get Offer

**Description:** User/Admin: Get offer details by ID

**Tags:** Offers & Promotions


**Parameters:**

- `offer_id` (path) — Offer ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Offer

**Description:** Admin: Update offer details

Can update:
- Title, description
- Discount value
- Minimum booking amount
- Max discount
- Validity dates
- Usage limit
- Active status

Note: Cannot change offer code

**Tags:** Offers & Promotions


**Parameters:**

- `offer_id` (path) — Offer ID


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Offer

**Description:** Admin: Delete offer

Can only delete offers that haven't been used.
For used offers, set isActive=false instead.

**Tags:** Offers & Promotions


**Parameters:**

- `offer_id` (path) — Offer ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/code/{code}`

### GET: Get Offer By Code

**Description:** Public: Get offer details by code

Useful for validating offer codes before applying.
Code is case-insensitive.

**Tags:** Offers & Promotions


**Parameters:**

- `code` (path) — Offer code (case-insensitive)


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/{offer_id}/toggle`

### PATCH: Toggle Offer Status

**Description:** Admin: Activate/deactivate offer

Toggle between active and inactive status.
Inactive offers cannot be applied to new bookings.

**Tags:** Offers & Promotions


**Parameters:**

- `offer_id` (path) — Offer ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/validate`

### POST: Validate Offer

**Description:** User: Validate if offer can be applied

Checks:
1. Offer exists and is active
2. Offer is within validity period
3. User hasn't exceeded usage limit
4. Booking amount meets minimum requirement
5. Offer hasn't reached total usage limit

Returns:
- Offer details
- Discount amount
- Final amount after discount

Does NOT create usage record (use /apply for that)

**Tags:** Offers & Promotions


**Parameters:**

- `code` (query) — Offer code to validate

- `booking_amount` (query) — Booking amount


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/apply`

### POST: Apply Offer

**Description:** User: Apply offer to booking

Process:
1. Validates offer
2. Calculates discount
3. Creates usage record
4. Increments offer used count

Returns:
- Offer details
- Discount applied
- Final amount
- Usage record

Note: Call this during booking creation/payment

**Tags:** Offers & Promotions


**Parameters:**

- `code` (query) — Offer code to apply

- `booking_id` (query) — Booking ID

- `booking_amount` (query) — Booking amount


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/usage/me`

### GET: Get My Offer Usage

**Description:** User: Get my offer usage history

Shows all offers I've used with:
- Offer details
- Booking ID
- Discount received
- Date used

**Tags:** Offers & Promotions


**Parameters:**

- `page` (query) — Page number

- `page_size` (query) — Items per page


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/usage/user/{user_id}`

### GET: Get User Offer Usage

**Description:** Admin: Get user's offer usage history

View all offers used by a specific user.

**Tags:** Offers & Promotions


**Parameters:**

- `user_id` (path) — User ID

- `page` (query) — Page number

- `page_size` (query) — Items per page


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/{offer_id}/stats`

### GET: Get Offer Statistics

**Description:** Admin: Get usage statistics for specific offer

Returns:
- Total usage count
- Total discount given
- Unique users who used it
- Remaining usage (if limit set)

Useful for analyzing offer performance.

**Tags:** Offers & Promotions


**Parameters:**

- `offer_id` (path) — Offer ID


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/offers/statistics/overview`

### GET: Get Offers Overview

**Description:** Admin: Get overall offers statistics

Returns:
- Total offers created
- Active offers count
- Total usage across all offers
- Total discount given
- Top 5 most used offers

Dashboard overview for offer performance.

**Tags:** Offers & Promotions


**Responses:**

- `200` — Successful Response


---


## `/settings/`

### GET: Get Company Settings

**Description:** 

**Tags:** Company Settings


**Responses:**

- `200` — Successful Response


---

### PUT: Update Company Settings

**Description:** 

**Tags:** Company Settings


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/reviews/`

### POST: Create Review

**Description:** 

**Tags:** Reviews


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/reviews/vehicle/{vehicle_id}`

### GET: Get Vehicle Reviews

**Description:** 

**Tags:** Reviews


**Parameters:**

- `vehicle_id` (path) — 

- `status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/reviews/my-reviews`

### GET: Get My Reviews

**Description:** 

**Tags:** Reviews


**Responses:**

- `200` — Successful Response


---


## `/reviews/{review_id}`

### GET: Get Review

**Description:** 

**Tags:** Reviews


**Parameters:**

- `review_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Review

**Description:** 

**Tags:** Reviews


**Parameters:**

- `review_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Review

**Description:** 

**Tags:** Reviews


**Parameters:**

- `review_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/reviews/{review_id}/helpful`

### PATCH: Mark Helpful

**Description:** 

**Tags:** Reviews


**Parameters:**

- `review_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/reviews/admin/pending`

### GET: Get Pending Reviews

**Description:** 

**Tags:** Reviews


**Responses:**

- `200` — Successful Response


---


## `/reviews/{review_id}/approve`

### PATCH: Approve Review

**Description:** 

**Tags:** Reviews


**Parameters:**

- `review_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/reviews/{review_id}/hide`

### PATCH: Hide Review

**Description:** 

**Tags:** Reviews


**Parameters:**

- `review_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/reviews/{review_id}/admin-response`

### POST: Add Admin Response

**Description:** 

**Tags:** Reviews


**Parameters:**

- `review_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/support/tickets`

### POST: Create Ticket

**Description:** 

**Tags:** Support Tickets


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: Get All Tickets

**Description:** 

**Tags:** Support Tickets


**Parameters:**

- `status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/support/tickets/my`

### GET: Get My Tickets

**Description:** 

**Tags:** Support Tickets


**Responses:**

- `200` — Successful Response


---


## `/support/tickets/{ticket_id}`

### GET: Get Ticket

**Description:** 

**Tags:** Support Tickets


**Parameters:**

- `ticket_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Ticket

**Description:** 

**Tags:** Support Tickets


**Parameters:**

- `ticket_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/support/tickets/{ticket_id}/assign`

### PATCH: Assign Ticket

**Description:** 

**Tags:** Support Tickets


**Parameters:**

- `ticket_id` (path) — 

- `admin_id` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/support/tickets/{ticket_id}/close`

### PATCH: Close Ticket

**Description:** 

**Tags:** Support Tickets


**Parameters:**

- `ticket_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/support/responses`

### POST: Add Response

**Description:** Add response to ticket

Request body:
{
  "ticketId": "TCKT20251030154941",
  "message": "Your message here",
  "attachments": [],
  "isInternal": false
}

**Tags:** Support Tickets


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/support/tickets/{ticket_id}/responses`

### GET: Get Ticket Responses

**Description:** 

**Tags:** Support Tickets


**Parameters:**

- `ticket_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/backups/`

### POST: Create Backup

**Description:** 

**Tags:** Backup & Restore


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Backups

**Description:** 

**Tags:** Backup & Restore


**Parameters:**

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/backups/{backup_id}`

### GET: Get Backup

**Description:** 

**Tags:** Backup & Restore


**Parameters:**

- `backup_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Backup

**Description:** 

**Tags:** Backup & Restore


**Parameters:**

- `backup_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/backups/restore`

### POST: Restore Backup

**Description:** 

**Tags:** Backup & Restore


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/backups/restores/history`

### GET: List Restores

**Description:** 

**Tags:** Backup & Restore


**Parameters:**

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/gps/vehicles/{vehicle_id}/location`

### POST: Update Vehicle Location

**Description:** Update vehicle location (called by GPS device webhook or background poller)

**Automatic Calculations:**
- `isMoving`: Based on speed threshold (>5 km/h)
- `totalDistance`: Cumulative distance from start
- `maxSpeed`: Highest speed recorded
- `tripDuration`: Minutes since first location
- `speedViolationCount`: Count of times speed exceeded 80 km/h

**Duplicate Prevention:** Automatically skips if same timestamp exists

**Tags:** GPS Tracking


**Parameters:**

- `vehicle_id` (path) — 

- `gpsDeviceId` (query) — GPS device identifier

- `latitude` (query) — Latitude (-90 to 90)

- `longitude` (query) — Longitude (-180 to 180)

- `speed` (query) — Speed in km/h

- `heading` (query) — Heading in degrees

- `timestamp` (query) — GPS timestamp (ISO 8601)


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### GET: Get Vehicle Location

**Description:** Get current location of a vehicle

**Access Control:**
- Users can see location of vehicles in their active bookings
- Admins can see any vehicle location

**Tags:** GPS Tracking


**Parameters:**

- `vehicle_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/gps/vehicles/locations`

### GET: Get All Vehicle Locations

**Description:** Get all vehicle locations (Admin only)

**Use Cases:**
- Fleet management dashboard
- Real-time vehicle tracking map
- Monitoring vehicle movement

**Filters:**
- `is_moving`: true/false - Filter by movement status
- `has_booking`: true/false - Filter by active booking status

**Tags:** GPS Tracking


**Parameters:**

- `is_moving` (query) — Filter by moving status

- `has_booking` (query) — Filter by booking status


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/gps/bookings/{booking_id}/location-history`

### GET: Get Booking Location History

**Description:** Get location history for a booking

**Access Control:**
- Users can see history of their own bookings
- Admins can see any booking history

**Filters:**
- `start_time`: Filter from specific date/time
- `end_time`: Filter to specific date/time
- `violations_only`: Show only speed violation records

**Tags:** GPS Tracking


**Parameters:**

- `booking_id` (path) — 

- `start_time` (query) — Start time (ISO 8601)

- `end_time` (query) — End time (ISO 8601)

- `violations_only` (query) — Show only speed violations


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/gps/vehicles/{vehicle_id}/location-history`

### GET: Get Vehicle Location History

**Description:** Get location history for a vehicle (Admin only)

**Use Cases:**
- Vehicle usage analysis
- Maintenance planning
- Route optimization
- Historical tracking

**Parameters:**
- `hours`: Number of hours to look back (default: 24, max: 720 = 30 days)

**Tags:** GPS Tracking


**Parameters:**

- `vehicle_id` (path) — 

- `hours` (query) — Number of hours (max 30 days)


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/gps/sync/gps-data`

### POST: Sync Gps Data

**Description:** Manually trigger GPS data sync from MockAPI

**Source:** https://68c557a5a712aaca2b687ffd.mockapi.io/api/gps

**Duplicate Prevention:**
- Checks existing timestamps before processing
- Skips duplicate records in the same batch
- Uses unique indexes at database level

**Note:** Background poller already runs this automatically every 10 seconds.
This endpoint is for manual testing or forced sync.

**Tags:** GPS Tracking


**Responses:**

- `200` — Successful Response


---


## `/gps/sync/gps-data/status`

### GET: Get Gps Sync Status

**Description:** Get GPS sync status (synchronous version for testing)

**Returns:**
- Total records fetched from MockAPI
- Records processed (new/updated)
- Records skipped (duplicates)
- Any errors encountered

**Tags:** GPS Tracking


**Responses:**

- `200` — Successful Response


---


## `/gps/poller/status`

### GET: Get Poller Status

**Description:** Get GPS poller status and statistics

**Tags:** GPS Tracking


**Responses:**

- `200` — Successful Response


---


## `/gps/poller/interval/{seconds}`

### POST: Set Poller Interval

**Description:** Change GPS poller interval

**Parameters:**
- `seconds`: New interval in seconds (min: 1, max: 300)

**Recommended Values:**
- 2 seconds: High-frequency tracking (emergency, law enforcement)
- 5 seconds: Real-time tracking (ride-sharing, delivery)
- 10 seconds: Standard fleet tracking (rental vehicles) ✅ DEFAULT
- 30 seconds: Low-frequency tracking (long-distance, trucks)
- 60+ seconds: Battery-saving mode

**Tags:** GPS Tracking


**Parameters:**

- `seconds` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/gps/bookings/{booking_id}/trip-summary`

### GET: Get Trip Summary

**Description:** Get trip summary for a booking

**Returns:**
- Total distance traveled (km)
- Maximum speed recorded (km/h)
- Average speed (km/h)
- Speed violations count
- Trip duration (minutes)
- Number of GPS data points

**Tags:** GPS Tracking


**Parameters:**

- `booking_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/notifications/my-notifications`

### GET: Get My Notifications

**Description:** Get current user's notifications

**Tags:** Notifications


**Parameters:**

- `unread_only` (query) — Show only unread notifications

- `limit` (query) — Number of notifications


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/notifications/unread-count`

### GET: Get Unread Count

**Description:** Get unread notification count (for badge)

**Tags:** Notifications


**Responses:**

- `200` — Successful Response


---


## `/notifications/{notification_id}/read`

### PATCH: Mark As Read

**Description:** Mark notification as read

**Tags:** Notifications


**Parameters:**

- `notification_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/notifications/mark-all-read`

### POST: Mark All As Read

**Description:** Mark all notifications as read

**Tags:** Notifications


**Responses:**

- `200` — Successful Response


---


## `/notifications/{notification_id}`

### DELETE: Delete Notification

**Description:** Delete notification

**Tags:** Notifications


**Parameters:**

- `notification_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/notifications/broadcast`

### POST: Broadcast Notification

**Description:** Admin: Broadcast notification to all connected users

**Tags:** Notifications


**Parameters:**

- `title` (query) — Notification title

- `message` (query) — Notification message


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/notifications/send`

### POST: Send Notification

**Description:** Admin: Send notification to specific user

**Tags:** Notifications


**Parameters:**

- `user_id` (query) — Target user ID

- `notification_type` (query) — Notification type

- `title` (query) — Title

- `message` (query) — Message


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/`

### GET: Root

**Description:** API root endpoint

**Tags:** Root


**Responses:**

- `200` — Successful Response


---


## `/health`

### GET: Health Endpoint

**Description:** Health check endpoint

**Tags:** Health


**Responses:**

- `200` — Successful Response


---
