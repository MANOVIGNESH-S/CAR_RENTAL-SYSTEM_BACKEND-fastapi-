from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal
from app.core.database import get_db
from app.core.security import require_admin, get_current_account
from app.schemas.vehicles import (
    VehicleCreate, VehicleUpdate, VehicleResponse, VehicleDetailResponse,
    VehicleFilters, PaginatedVehiclesResponse, SortByEnum, VehicleCategoryEnum,
    VehicleSpecificationCreate, VehicleSpecificationUpdate, VehicleSpecificationResponse,
    VehicleFeaturesCreate, VehicleFeaturesUpdate, VehicleFeaturesResponse,
    VehicleTestimonialCreate, VehicleTestimonialUpdate, VehicleTestimonialResponse
)
from app.services.vehicle_service import VehicleService
from datetime import date, time


router = APIRouter()


# ========== VEHICLE CRUD ==========

@router.post("/", response_model=VehicleResponse, status_code=201)
def create_vehicle(
    data: VehicleCreate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Add new vehicle to fleet"""
    return VehicleService(db).create_vehicle(data)


@router.get("/filter-options")
def get_filter_options(db: Session = Depends(get_db)):
    """Public: Get available filter options dynamically"""
    return VehicleService(db).get_filter_options()


@router.get("/", response_model=PaginatedVehiclesResponse)
def list_vehicles(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    sort_by: SortByEnum = Query(SortByEnum.relevance, description="Sort order"),
    
    # Search
    search: Optional[str] = Query(None, description="Search by brand, model, name, or carId"),
    
    # Filters
    category: Optional[List[VehicleCategoryEnum]] = Query(None, description="Filter by category"),
    brand: Optional[List[str]] = Query(None, description="Filter by brand"),
    seater: Optional[List[int]] = Query(None, description="Filter by seating capacity"),
    fuel_type: Optional[List[str]] = Query(None, description="Filter by fuel type"),
    gearbox: Optional[List[str]] = Query(None, description="Filter by transmission"),
    min_price: Optional[Decimal] = Query(None, ge=0, description="Min price per day"),
    max_price: Optional[Decimal] = Query(None, ge=0, description="Max price per day"),
    min_rating: Optional[Decimal] = Query(None, ge=0, le=5, description="Min rating"),
    available_only: Optional[bool] = Query(None, description="Show only available vehicles"),
    location: Optional[str] = Query(None, description="Filter by location"),
    
    #:Date/time filters for booking availability
    start_date: Optional[date] = Query(None, description="Booking start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Booking end date (YYYY-MM-DD)"),
    start_time: Optional[time] = Query(None, description="Booking start time (HH:MM:SS)"),
    end_time: Optional[time] = Query(None, description="Booking end time (HH:MM:SS)"),
    
    db: Session = Depends(get_db)
):
    """
    Public: List vehicles with advanced filters, sorting, and pagination
    
    - Use start_date & end_date to find vehicles WITHOUT booking conflicts
    - Only shows truly available vehicles for your selected dates
    
    Example:
    GET /vehicles/?start_date=2025-11-05&end_date=2025-11-08&category=SUV
    
    Returns only SUVs available Nov 5-8 (excludes vehicles with conflicting bookings)
    """
    
    filters = VehicleFilters(
        search=search,
        category=category,
        brand=brand,
        seater=seater,
        fuel_type=fuel_type,
        gearbox=gearbox,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        available_only=available_only,
        location=location,
        start_date=start_date,  #
       end_date=end_date,      #
       start_time=start_time,  #
       end_time=end_time       #
   )
    
    return VehicleService(db).list_vehicles_with_filters(filters, page, page_size, sort_by)


# ========== TESTIMONIALS ========== 

@router.get("/testimonials", response_model=List[VehicleTestimonialResponse])
def get_all_testimonials(db: Session = Depends(get_db)):
    """Public: Get all testimonials across all vehicles"""
    return VehicleService(db).get_all_testimonials()


@router.post("/testimonials", response_model=VehicleTestimonialResponse, status_code=201)
def create_testimonial(
    data: VehicleTestimonialCreate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Add testimonial for a vehicle"""
    return VehicleService(db).create_testimonial(data)


@router.get("/testimonials/{testimonial_id}", response_model=VehicleTestimonialResponse)
def get_testimonial(testimonial_id: int, db: Session = Depends(get_db)):
    """Public: Get single testimonial by ID"""
    return VehicleService(db).get_testimonial_by_id(testimonial_id)


@router.put("/testimonials/{testimonial_id}", response_model=VehicleTestimonialResponse)
def update_testimonial(
    testimonial_id: int,
    data: VehicleTestimonialUpdate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Update testimonial"""
    return VehicleService(db).update_testimonial(testimonial_id, data)


@router.delete("/testimonials/{testimonial_id}")
def delete_testimonial(
    testimonial_id: int,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Delete testimonial"""
    return VehicleService(db).delete_testimonial(testimonial_id)


# ========== SPECIFICATIONS ==========

@router.post("/specifications", response_model=VehicleSpecificationResponse, status_code=201)
def create_vehicle_specification(
    data: VehicleSpecificationCreate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Add specifications to a vehicle"""
    return VehicleService(db).create_specification(data)


# ========== FEATURES ==========

@router.post("/features", response_model=VehicleFeaturesResponse, status_code=201)
def create_vehicle_features(
    data: VehicleFeaturesCreate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Add features to a vehicle"""
    return VehicleService(db).create_features(data)


# ========== DYNAMIC VEHICLE ROUTES ==========

@router.get("/{vehicle_id}", response_model=VehicleDetailResponse)
def get_vehicle_detail(vehicle_id: int, db: Session = Depends(get_db)):
    """Public: Get complete vehicle details with specs, features, and testimonials"""
    return VehicleService(db).get_vehicle_detail(vehicle_id)


@router.put("/{vehicle_id}", response_model=VehicleResponse)
def update_vehicle(
    vehicle_id: int,
    data: VehicleUpdate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Update vehicle details"""
    return VehicleService(db).update_vehicle(vehicle_id, data)


@router.delete("/{vehicle_id}")
def delete_vehicle(
    vehicle_id: int,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Delete vehicle from fleet"""
    return VehicleService(db).delete_vehicle(vehicle_id)


@router.get("/{vehicle_id}/testimonials", response_model=List[VehicleTestimonialResponse])
def list_vehicle_testimonials(vehicle_id: int, db: Session = Depends(get_db)):
    """Public: List all testimonials for a specific vehicle"""
    return VehicleService(db).list_testimonials(vehicle_id)


@router.put("/{vehicle_id}/specifications", response_model=VehicleSpecificationResponse)
def update_vehicle_specification(
    vehicle_id: int,
    data: VehicleSpecificationUpdate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Update vehicle specifications"""
    return VehicleService(db).update_specification(vehicle_id, data)


@router.put("/{vehicle_id}/features", response_model=VehicleFeaturesResponse)
def update_vehicle_features(
    vehicle_id: int,
    data: VehicleFeaturesUpdate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Update vehicle features"""
    return VehicleService(db).update_features(vehicle_id, data)