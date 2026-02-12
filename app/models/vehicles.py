from sqlalchemy import Column, Integer, String, Text, Boolean, Enum, DECIMAL, JSON, TIMESTAMP, ForeignKey, CheckConstraint, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class VehicleCategoryEnum(enum.Enum):
    Economy = "Economy"
    Compact = "Compact"
    SUV = "SUV"
    Luxury = "Luxury"


class Vehicle(Base):
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    carId = Column(String(50), unique=True, nullable=False, index=True)
    gpsDeviceId = Column(String(50), unique=True, nullable=True, index=True)
    name = Column(String(100), nullable=False)
    brand = Column(String(50), nullable=False, index=True)
    model = Column(String(50), nullable=False)
    modelYear = Column(Integer, nullable=False)
    category = Column(Enum(VehicleCategoryEnum), nullable=False, index=True)
    pricePerDay = Column(DECIMAL(10, 2), nullable=False)
    pricePerHour = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    shortDescription = Column(Text, nullable=True)
    fullDescription = Column(Text, nullable=True)
    whyChooseText = Column(Text, nullable=True)
    rating = Column(DECIMAL(3, 2), default=0, nullable=False)
    totalReviews = Column(Integer, default=0, nullable=False)
    availability = Column(Boolean, default=True, nullable=False, index=True)
    maintenance = Column(Boolean, default=False, nullable=False)
    location = Column(String(100), nullable=False, index=True)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    lastModified = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        Index('idx_vehicles_availability_category', 'availability', 'category'),
        Index('idx_vehicles_location_availability', 'location', 'availability'),
        CheckConstraint('rating >= 0 AND rating <= 5', name='check_vehicle_rating'),
        CheckConstraint('"pricePerDay" > 0', name='check_vehicle_price_per_day'),
        CheckConstraint('"pricePerHour" > 0', name='check_vehicle_price_per_hour'),
    )
    
    specifications = relationship("VehicleSpecification", back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    features = relationship("VehicleFeature", back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    testimonials = relationship("VehicleTestimonial", back_populates="vehicle", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="vehicle")
    booking_car_changes_previous = relationship("BookingCarChange", foreign_keys="[BookingCarChange.previousCarId]", back_populates="previous_vehicle")
    booking_car_changes_new = relationship("BookingCarChange", foreign_keys="[BookingCarChange.newCarId]", back_populates="new_vehicle")


class VehicleSpecification(Base):
    __tablename__ = "vehicle_specifications"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    vehicleId = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    seater = Column(Integer, nullable=False)
    gearbox = Column(String(50), nullable=False)
    engine = Column(String(100), nullable=False)
    engineCapacity = Column(String(50), nullable=False)
    driveType = Column(String(50), nullable=False)
    fuelType = Column(String(30), nullable=False, index=True)
    exteriorColor = Column(String(50), nullable=False)
    interior = Column(String(100), nullable=False)
    mainImage = Column(Text, nullable=False)
    interiorImage = Column(Text, nullable=True)
    sideImage = Column(Text, nullable=True)
    model3D_url = Column(Text, nullable=True)
    model3D_fileSize = Column(Integer, nullable=True)
    model3D_format = Column(String(10), default="glb")
    model3D_uploadedAt = Column(TIMESTAMP(timezone=True), nullable=True)
    lastModified = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        CheckConstraint('seater > 0', name='check_seater_positive'),
    )
    
    vehicle = relationship("Vehicle", back_populates="specifications")


class VehicleFeature(Base):
    __tablename__ = "vehicle_features"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    vehicleId = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    keyFeatures = Column(JSON, nullable=True)
    luxuryFeatures = Column(JSON, nullable=True)
    safetyFeatures = Column(JSON, nullable=True)
    rating = Column(JSON, nullable=True)
    lastModified = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    vehicle = relationship("Vehicle", back_populates="features")


class VehicleTestimonial(Base):
    __tablename__ = "vehicle_testimonials"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    vehicleId = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    testimonialText = Column(Text, nullable=False)
    testimonialAuthor = Column(String(100), nullable=False)
    testimonialLocation = Column(String(100), nullable=False)
    rating = Column(DECIMAL(3, 2), nullable=False)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        CheckConstraint('rating >= 1 AND rating <= 5', name='check_testimonial_rating'),
    )
    
    vehicle = relationship("Vehicle", back_populates="testimonials")