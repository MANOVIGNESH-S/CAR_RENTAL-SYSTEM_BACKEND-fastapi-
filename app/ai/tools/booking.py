from typing import Optional, Type, Union
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from decimal import Decimal
from app.services.vehicle_service import VehicleService
from app.services.booking_service import BookingService
from app.schemas.bookings import BookingCreate
from app.models.documents import UserDocuments
from app.core.database import SessionLocal


class BookVehicleInput(BaseModel):
    vehicle_id: Union[int, str] = Field(..., description="The ID of the vehicle to book")
    user_id: Union[int, str] = Field(..., description="The User ID provided in the system context")
    start_date: str = Field(..., description="YYYY-MM-DD")
    end_date: str = Field(..., description="YYYY-MM-DD")
    is_hourly: Union[bool, str] = Field(False, description="Set to True for hourly booking, False for daily")
    start_time: Optional[str] = Field("09:00", description="HH:MM (24-hour format), required for hourly")
    end_time: Optional[str] = Field("18:00", description="HH:MM (24-hour format), required for hourly")
    special_instructions: Optional[str] = Field("Booked via AI Chatbot", description="Any special requests")

    @field_validator("is_hourly", mode="before")
    @classmethod
    def coerce_bool(cls, v):
        if isinstance(v, str):
            return v.lower() == "true"
        return v

class BookVehicleTool(BaseTool):
    name: str = "book_vehicle"
    description: str = "Create a booking. REQUIRED: vehicle_id, start_date, end_date. Optional: is_hourly, start_time, end_time."
    args_schema: Type[BaseModel] = BookVehicleInput

    def _run(self, user_id: int, vehicle_id: int, start_date: str, end_date: str, 
             is_hourly: Union[bool, str] = False, start_time: str = "09:00", end_time: str = "18:00",
             special_instructions: str = "Booked via AI"):
        
        try:
            user_id = int(user_id)
            vehicle_id = int(vehicle_id)
            is_hourly = bool(is_hourly)

        except ValueError:
            return "Error: User ID and Vehicle ID must be valid numbers."

        db = SessionLocal()

        try:
            documents = db.query(UserDocuments).filter(UserDocuments.userId == user_id).first()
            if not documents or not documents.licenseNumber:
                return "Error: You must upload your Driving License in your profile before booking."
            
            assigned_license = documents.licenseNumber

            vehicle_service = VehicleService(db)
            vehicle = vehicle_service.get_vehicle_by_id(vehicle_id)
            if not vehicle: return "Error: Vehicle not found."

            s_date = datetime.strptime(start_date, "%Y-%m-%d").date()
            e_date = datetime.strptime(end_date, "%Y-%m-%d").date()
            
            try:
                s_time = datetime.strptime(start_time, "%H:%M").time()
                e_time = datetime.strptime(end_time, "%H:%M").time()
            except ValueError:
                return "Error: Time must be in HH:MM format (e.g., 14:30)"

            days = 0
            hours = 0
            base_amount = Decimal('0')

            if is_hourly:
                start_dt = datetime.combine(s_date, s_time)
                end_dt = datetime.combine(e_date, e_time)
                diff = end_dt - start_dt
                hours = int(diff.total_seconds() / 3600)
                
                if hours < 2: hours = 2
                
                if not vehicle.pricePerHour:
                    return "Error: This vehicle does not support hourly booking."
                
                price_per_hour = Decimal(str(vehicle.pricePerHour))
                base_amount = price_per_hour * Decimal(hours)
                
            else:
                days = (e_date - s_date).days
                if days < 1: days = 1
                
                price_per_day = Decimal(str(vehicle.pricePerDay))
                base_amount = price_per_day * Decimal(days)

            tax_amount = base_amount * Decimal('0.18') 
            total_amount = base_amount + tax_amount
            
            security_deposit = total_amount * Decimal('5')

            booking_data = BookingCreate(
                userId=user_id,
                vehicleId=vehicle_id,
                startDate=s_date,
                endDate=e_date,
                startTime=s_time, 
                endTime=e_time,  
                pickupLocation=vehicle.location or "Main Hub",
                returnLocation=vehicle.location or "Main Hub",
                isHourlyRate=is_hourly,
                hours=hours,
                days=days,
                baseAmount=base_amount,
                additionalServicesAmount=Decimal('0'),
                taxAmount=tax_amount,
                totalAmount=total_amount,
                securityDeposit=security_deposit,
                currency="INR",
                assignedLicense=assigned_license,
                specialInstructions=special_instructions
            )

            booking_service = BookingService(db)
            booking = booking_service.create_booking(
                data=booking_data, 
                current_user_id=user_id
            )

            return (f"SUCCESS! Booking Confirmed.\n"
                    f"Booking ID: {booking.bookingId}\n"
                    f"Type: {'Hourly' if is_hourly else 'Daily'} ({hours if is_hourly else days} {'hrs' if is_hourly else 'days'})\n"
                    f"Total: ₹{total_amount:.2f}\n"
                    f"Deposit Required: ₹{security_deposit:.2f}")

        except Exception as e:
            return f"Booking Failed: {str(e)}"
        finally:
            db.close()