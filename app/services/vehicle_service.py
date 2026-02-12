from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from fastapi import HTTPException, status
from app.models.vehicles import (
    Vehicle, VehicleSpecification, VehicleFeature, VehicleTestimonial
)
timedelta = __import__('datetime').timedelta
from app.models.bookings import Booking
from app.schemas.vehicles import (
    VehicleCreate, VehicleUpdate, VehicleFilters,
    VehicleSpecificationCreate, VehicleSpecificationUpdate,
    VehicleFeaturesCreate, VehicleFeaturesUpdate,
    VehicleTestimonialCreate, VehicleTestimonialUpdate,
    SortByEnum
)
from app.schemas.bookings import BookingStatusEnum
from typing import Optional, List
from decimal import Decimal
from datetime import date, time, datetime
import math
from sqlalchemy import or_, and_, func, not_
from app.models.bookings import Booking, BookingStatusEnum


class VehicleService:
    def __init__(self, db: Session):
        self.db = db
    
    
    def _check_vehicle_available_for_daily(
        self, 
        vehicle_id: int, 
        start_date: date, 
        end_date: date
    ) -> bool:
        """
        Check if vehicle is available for daily booking
        
        Returns True if available, False if booked
        """
        # Check for any conflicting daily bookings
        daily_conflict = self.db.query(Booking).filter(
            Booking.vehicleId == vehicle_id,
            Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
            Booking.isHourlyRate == False,
            or_(
                and_(Booking.startDate <= start_date, Booking.endDate >= start_date),
                and_(Booking.startDate <= end_date, Booking.endDate >= end_date),
                and_(Booking.startDate >= start_date, Booking.endDate <= end_date)
            )
        ).first()
        
        if daily_conflict:
            return False
        
        current_date = start_date
        while current_date <= end_date:
            hourly_conflict = self.db.query(Booking).filter(
                Booking.vehicleId == vehicle_id,
                Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
                Booking.isHourlyRate == True,
                Booking.startDate == current_date
            ).first()
            
            if hourly_conflict:
                return False
            
            current_date += timedelta(days=1)
        
        return True
    
    def _check_vehicle_available_for_hourly(
        self,
        vehicle_id: int,
        booking_date: date,
        start_time: time,
        end_time: time
    ) -> bool:
        """
        Check if vehicle is available for hourly booking
        
        Returns True if available, False if booked
        """
        # Check for daily bookings that block the entire day
        daily_conflict = self.db.query(Booking).filter(
            Booking.vehicleId == vehicle_id,
            Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
            Booking.isHourlyRate == False,
            Booking.startDate <= booking_date,
            Booking.endDate >= booking_date
        ).first()
        
        if daily_conflict:
            return False
        
        # Check for overlapping hourly bookings
        hourly_conflict = self.db.query(Booking).filter(
            Booking.vehicleId == vehicle_id,
            Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
            Booking.isHourlyRate == True,
            Booking.startDate == booking_date,
            or_(
                and_(Booking.startTime <= start_time, Booking.endTime > start_time),
                and_(Booking.startTime < end_time, Booking.endTime >= end_time),
                and_(Booking.startTime >= start_time, Booking.endTime <= end_time)
            )
        ).first()
        
        return hourly_conflict is None
    
    def get_available_vehicles(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        is_hourly: bool = False,
        start_time: Optional[time] = None,
        end_time: Optional[time] = None,
        filters: Optional[VehicleFilters] = None,
        page: int = 1,
        page_size: int = 10,
        sort_by: SortByEnum = SortByEnum.relevance,
        check_maintenance_flag: bool = True
    ):
        """
        Get available vehicles based on date/time with booking conflict checking
        
        Params:
        - check_maintenance_flag: If True, respects availability/maintenance flags
                                  If False, only checks bookings (ignores flags)
        """
        from datetime import timedelta
        
        # Start with base query
        query = self.db.query(Vehicle).outerjoin(VehicleSpecification)
        
        conditions = []
        
        # Apply maintenance/availability flags if requested
        if check_maintenance_flag:
            conditions.append(Vehicle.availability == True)
            conditions.append(Vehicle.maintenance == False)
        
        # Apply other filters
        if filters:
            if filters.search:
                search_term = f"%{filters.search}%"
                conditions.append(
                    or_(
                        Vehicle.brand.ilike(search_term),
                        Vehicle.model.ilike(search_term),
                        Vehicle.name.ilike(search_term),
                        Vehicle.carId.ilike(search_term)
                    )
                )
            
            if filters.category:
                conditions.append(Vehicle.category.in_(filters.category))
            
            if filters.brand:
                conditions.append(Vehicle.brand.in_(filters.brand))
            
            if filters.seater:
                conditions.append(VehicleSpecification.seater.in_(filters.seater))
            
            if filters.fuel_type:
                conditions.append(VehicleSpecification.fuelType.in_(filters.fuel_type))
            
            if filters.gearbox:
                conditions.append(VehicleSpecification.gearbox.in_(filters.gearbox))
            
            if filters.min_price is not None:
                conditions.append(Vehicle.pricePerDay >= filters.min_price)
            
            if filters.max_price is not None:
                conditions.append(Vehicle.pricePerDay <= filters.max_price)
            
            if filters.min_rating is not None:
                conditions.append(Vehicle.rating >= filters.min_rating)
            
            if filters.location:
                conditions.append(Vehicle.location.ilike(f"%{filters.location}%"))
        
        if conditions:
            query = query.filter(and_(*conditions))
        
        # Get all vehicles matching filters
        all_vehicles = query.distinct().all()
        
        # Filter by booking availability
        available_vehicles = []
        
        if start_date and end_date and not is_hourly:
            # DAILY BOOKING CHECK
            for vehicle in all_vehicles:
                if self._check_vehicle_available_for_daily(vehicle.id, start_date, end_date):
                    available_vehicles.append(vehicle)
        
        elif is_hourly and start_date and start_time and end_time:
            # HOURLY BOOKING CHECK
            for vehicle in all_vehicles:
                if self._check_vehicle_available_for_hourly(
                    vehicle.id, start_date, start_time, end_time
                ):
                    available_vehicles.append(vehicle)
        else:
            # No date filtering, return all matching filters
            available_vehicles = all_vehicles
        
        # Apply sorting
        if sort_by == SortByEnum.price_low_high:
            available_vehicles.sort(key=lambda v: v.pricePerDay)
        elif sort_by == SortByEnum.price_high_low:
            available_vehicles.sort(key=lambda v: v.pricePerDay, reverse=True)
        elif sort_by == SortByEnum.rating:
            available_vehicles.sort(key=lambda v: v.rating or 0, reverse=True)
        elif sort_by == SortByEnum.newest:
            available_vehicles.sort(key=lambda v: v.createdAt, reverse=True)
        else:  # relevance
            available_vehicles.sort(
                key=lambda v: (v.rating or 0, v.totalReviews or 0), 
                reverse=True
            )
        
        # Pagination
        total = len(available_vehicles)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        paginated_vehicles = available_vehicles[offset:offset + page_size]
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "vehicles": paginated_vehicles
        }
    
    # ========== VEHICLE CRUD ==========
    
    def create_vehicle(self, data: VehicleCreate):
        existing = self.db.query(Vehicle).filter(Vehicle.carId == data.carId).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Vehicle with carId '{data.carId}' already exists"
            )
        
        vehicle = Vehicle(**data.model_dump())
        
        self.db.add(vehicle)
        self.db.commit()
        self.db.refresh(vehicle)
        
        return vehicle
    
    def get_vehicle_by_id(self, vehicle_id: int):
        vehicle = self.db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle with ID {vehicle_id} not found"
            )
        return vehicle
    
    def get_vehicle_detail(self, vehicle_id: int):
        vehicle = self.get_vehicle_by_id(vehicle_id)
        
        specifications = self.db.query(VehicleSpecification).filter(
            VehicleSpecification.vehicleId == vehicle_id
        ).first()
        
        features = self.db.query(VehicleFeature).filter(
            VehicleFeature.vehicleId == vehicle_id
        ).first()
        
        testimonials = self.db.query(VehicleTestimonial).filter(
            VehicleTestimonial.vehicleId == vehicle_id
        ).order_by(VehicleTestimonial.createdAt.desc()).all()
        
        return {
            **vehicle.__dict__,
            "specifications": specifications,
            "features": features,
            "testimonials": testimonials
        }
    
    def update_vehicle(self, vehicle_id: int, data: VehicleUpdate):
        vehicle = self.get_vehicle_by_id(vehicle_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(vehicle, field, value)
        
        self.db.commit()
        self.db.refresh(vehicle)
        
        return vehicle
    
    def delete_vehicle(self, vehicle_id: int):
        vehicle = self.get_vehicle_by_id(vehicle_id)
        
        self.db.delete(vehicle)
        self.db.commit()
        
        return {"message": f"Vehicle '{vehicle.name}' deleted successfully"}
    
    
    def list_vehicles_with_filters(
        self,
        filters: VehicleFilters,
        page: int = 1,
        page_size: int = 10,
        sort_by: SortByEnum = SortByEnum.relevance
    ):

        query = self.db.query(Vehicle,VehicleSpecification.mainImage).outerjoin(VehicleSpecification)    

        conditions = []
        
        
        if filters.search:
            search_term = f"%{filters.search}%"
            conditions.append(
                or_(
                    Vehicle.brand.ilike(search_term),
                    Vehicle.model.ilike(search_term),
                    Vehicle.name.ilike(search_term),
                    Vehicle.carId.ilike(search_term)
                )
            )
        
        if filters.category:
            conditions.append(Vehicle.category.in_(filters.category))
        
        if filters.brand:
            conditions.append(Vehicle.brand.in_(filters.brand))
        
        if filters.seater:
            conditions.append(VehicleSpecification.seater.in_(filters.seater))
        
        if filters.fuel_type:
            conditions.append(VehicleSpecification.fuelType.in_(filters.fuel_type))
        
        if filters.gearbox:
            conditions.append(VehicleSpecification.gearbox.in_(filters.gearbox))
        
        if filters.min_price is not None:
            conditions.append(Vehicle.pricePerDay >= filters.min_price)
        
        if filters.max_price is not None:
            conditions.append(Vehicle.pricePerDay <= filters.max_price)
        
        if filters.min_rating is not None:
            conditions.append(Vehicle.rating >= filters.min_rating)
        
        if filters.available_only:
            conditions.append(Vehicle.availability == True)
            conditions.append(Vehicle.maintenance == False)
        
        if filters.location:
            conditions.append(Vehicle.location.ilike(f"%{filters.location}%"))
        
        
        if filters.start_date and filters.end_date:
            conflicting_bookings_subquery = self.db.query(Booking.vehicleId).filter(
                Booking.status.in_([
                    BookingStatusEnum.pending,
                    BookingStatusEnum.confirmed,
                    BookingStatusEnum.in_progress
                ]),
                and_(
                    Booking.startDate <= filters.end_date,
                    Booking.endDate >= filters.start_date
                )
            ).distinct().subquery()
            
            conditions.append(
                not_(Vehicle.id.in_(
                    self.db.query(conflicting_bookings_subquery.c.vehicleId)
                ))
            )
            
            print(f"Date filter applied: {filters.start_date} to {filters.end_date}")
        
        
        if conditions:
            query = query.filter(and_(*conditions))
        
        
        if sort_by == SortByEnum.price_low_high:
            query = query.order_by(Vehicle.pricePerDay.asc())
        elif sort_by == SortByEnum.price_high_low:
            query = query.order_by(Vehicle.pricePerDay.desc())
        elif sort_by == SortByEnum.rating:
            query = query.order_by(Vehicle.rating.desc().nullslast())
        elif sort_by == SortByEnum.newest:
            query = query.order_by(Vehicle.createdAt.desc())
        elif sort_by == SortByEnum.available:
            query = query.order_by(
                func.case(
                    (Vehicle.availability == True, 1),
                    else_=2
                ),
                Vehicle.rating.desc()
            )
        else:  
            query = query.order_by(
                Vehicle.rating.desc().nullslast(),
                Vehicle.totalReviews.desc(),
                Vehicle.createdAt.desc()
            )
        
        
        total = query.distinct().count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        results = query.distinct().offset(offset).limit(page_size).all()
        vehicles = []
        for vehicle, main_image in results:
            vehicle_dict = vehicle.__dict__
            vehicle_dict['mainImage'] = main_image
            vehicles.append(vehicle_dict)

        print(f"Found {total} vehicles matching filters (page {page}/{total_pages})")
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "vehicles": vehicles
        }
    
    def get_filter_options(self):
        brands = self.db.query(Vehicle.brand).distinct().order_by(Vehicle.brand).all()
        categories = self.db.query(Vehicle.category).distinct().all()
        locations = self.db.query(Vehicle.location).distinct().order_by(Vehicle.location).all()
        
        fuel_types = self.db.query(VehicleSpecification.fuelType).distinct().all()
        gearboxes = self.db.query(VehicleSpecification.gearbox).distinct().all()
        seaters = self.db.query(VehicleSpecification.seater).distinct().order_by(VehicleSpecification.seater).all()
        
        price_range = self.db.query(
            func.min(Vehicle.pricePerDay),
            func.max(Vehicle.pricePerDay)
        ).first()
        
        return {
            "brands": [b[0] for b in brands if b[0]],
            "categories": [c[0].value for c in categories if c[0]],
            "locations": [l[0] for l in locations if l[0]],
            "fuel_types": [f[0] for f in fuel_types if f[0]],
            "gearboxes": [g[0] for g in gearboxes if g[0]],
            "seaters": [s[0] for s in seaters if s[0]],
            "price_range": {
                "min": float(price_range[0]) if price_range[0] else 0,
                "max": float(price_range[1]) if price_range[1] else 250000
            }
        }
    
    # ========== SPECIFICATIONS ==========
    
    def create_specification(self, data: VehicleSpecificationCreate):
        self.get_vehicle_by_id(data.vehicleId)
        
        existing = self.db.query(VehicleSpecification).filter(
            VehicleSpecification.vehicleId == data.vehicleId
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Specifications already exist for vehicle ID {data.vehicleId}"
            )
        
        spec = VehicleSpecification(**data.model_dump())
        
        self.db.add(spec)
        self.db.commit()
        self.db.refresh(spec)
        
        return spec
    
    def update_specification(self, vehicle_id: int, data: VehicleSpecificationUpdate):
        spec = self.db.query(VehicleSpecification).filter(
            VehicleSpecification.vehicleId == vehicle_id
        ).first()
        
        if not spec:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Specifications not found for vehicle ID {vehicle_id}"
            )
        
        update_data = data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(spec, field, value)
        
        self.db.commit()
        self.db.refresh(spec)
        
        return spec
    
    # ========== FEATURES ==========
    
    def create_features(self, data: VehicleFeaturesCreate):
        self.get_vehicle_by_id(data.vehicleId)
        
        existing = self.db.query(VehicleFeature).filter(
            VehicleFeature.vehicleId == data.vehicleId
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Features already exist for vehicle ID {data.vehicleId}"
            )
        
        features = VehicleFeature(**data.model_dump())
        
        self.db.add(features)
        self.db.commit()
        self.db.refresh(features)
        
        return features
    
    def update_features(self, vehicle_id: int, data: VehicleFeaturesUpdate):
        features = self.db.query(VehicleFeature).filter(
            VehicleFeature.vehicleId == vehicle_id
        ).first()
        
        if not features:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Features not found for vehicle ID {vehicle_id}"
            )
        
        update_data = data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(features, field, value)
        
        self.db.commit()
        self.db.refresh(features)
        
        return features
    
    # ========== TESTIMONIALS ==========
    
    def create_testimonial(self, data: VehicleTestimonialCreate):
        self.get_vehicle_by_id(data.vehicleId)
        
        testimonial = VehicleTestimonial(**data.model_dump())
        
        self.db.add(testimonial)
        self.db.commit()
        self.db.refresh(testimonial)
        
        return testimonial
    
    def list_testimonials(self, vehicle_id: int):
        self.get_vehicle_by_id(vehicle_id)
        
        return self.db.query(VehicleTestimonial).filter(
            VehicleTestimonial.vehicleId == vehicle_id
        ).order_by(VehicleTestimonial.createdAt.desc()).all()
    
    def get_testimonial_by_id(self, testimonial_id: int):
        testimonial = self.db.query(VehicleTestimonial).filter(
            VehicleTestimonial.id == testimonial_id
        ).first()
        
        if not testimonial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Testimonial with ID {testimonial_id} not found"
            )
        
        return testimonial
    
    def update_testimonial(self, testimonial_id: int, data: VehicleTestimonialUpdate):
        testimonial = self.get_testimonial_by_id(testimonial_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(testimonial, field, value)
        
        self.db.commit()
        self.db.refresh(testimonial)
        
        return testimonial

    def get_all_testimonials(self):
        return self.db.query(VehicleTestimonial).order_by(
            VehicleTestimonial.createdAt.desc()
        ).all()
    
    def delete_testimonial(self, testimonial_id: int):
        testimonial = self.get_testimonial_by_id(testimonial_id)
        
        vehicle_name = testimonial.vehicle.name
        author = testimonial.testimonialAuthor
        
        self.db.delete(testimonial)
        self.db.commit()
        
        return {
            "message": f"Testimonial by '{author}' for '{vehicle_name}' deleted successfully"
        }