from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import HTTPException, status
from app.schemas.reviews import ReviewCreate, ReviewUpdate, ReviewResponse, ReviewStatusEnum, AdminResponse
from datetime import datetime
from bson import ObjectId
from typing import List, Optional
from decimal import Decimal


class ReviewService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.reviews
    
    async def create_review(self, data: ReviewCreate) -> ReviewResponse:
        existing = await self.collection.find_one({"userId": data.userId, "bookingId": data.bookingId})
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="You already reviewed this booking")
        
        review_doc = {
            "userId": data.userId,
            "bookingId": data.bookingId,
            "vehicleId": data.vehicleId,
            "rating": float(data.rating),
            "reviewText": data.reviewText,
            "helpfulCount": 0,
            "images": data.images or [],
            "adminResponse": None,
            "reviewDate": datetime.utcnow(),
            "status": ReviewStatusEnum.pending.value
        }
        
        result = await self.collection.insert_one(review_doc)
        review_doc['id'] = str(result.inserted_id)
        review_doc.pop('_id')
        
        return ReviewResponse(**review_doc)
    
    async def get_review_by_id(self, review_id: str) -> ReviewResponse:
        if not ObjectId.is_valid(review_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid review ID")
        
        review = await self.collection.find_one({"_id": ObjectId(review_id)})
        if not review:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
        
        review['id'] = str(review.pop('_id'))
        return ReviewResponse(**review)
    
    async def get_reviews_by_vehicle(self, vehicle_id: int, status_filter: Optional[ReviewStatusEnum] = ReviewStatusEnum.approved) -> List[ReviewResponse]:
        query = {"vehicleId": vehicle_id}
        if status_filter:
            query["status"] = status_filter.value
        
        cursor = self.collection.find(query).sort("reviewDate", -1)
        reviews = []
        
        async for review in cursor:
            review['id'] = str(review.pop('_id'))
            reviews.append(ReviewResponse(**review))
        
        return reviews
    
    async def get_reviews_by_user(self, user_id: int) -> List[ReviewResponse]:
        cursor = self.collection.find({"userId": user_id}).sort("reviewDate", -1)
        reviews = []
        
        async for review in cursor:
            review['id'] = str(review.pop('_id'))
            reviews.append(ReviewResponse(**review))
        
        return reviews
    
    async def update_review(self, review_id: str, data: ReviewUpdate, user_id: int) -> ReviewResponse:
        if not ObjectId.is_valid(review_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid review ID")
        
        review = await self.collection.find_one({"_id": ObjectId(review_id)})
        if not review:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
        
        if review['userId'] != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your review")
        
        update_data = data.model_dump(exclude_unset=True, exclude_none=True)
        if 'rating' in update_data:
            update_data['rating'] = float(update_data['rating'])
        
        await self.collection.update_one({"_id": ObjectId(review_id)}, {"$set": update_data})
        
        return await self.get_review_by_id(review_id)
    
    async def delete_review(self, review_id: str, user_id: int):
        if not ObjectId.is_valid(review_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid review ID")
        
        review = await self.collection.find_one({"_id": ObjectId(review_id)})
        if not review:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
        
        if review['userId'] != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your review")
        
        await self.collection.delete_one({"_id": ObjectId(review_id)})
        return {"message": "Review deleted successfully"}
    
    async def approve_review(self, review_id: str, admin_id: int) -> ReviewResponse:
        if not ObjectId.is_valid(review_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid review ID")
        
        await self.collection.update_one(
            {"_id": ObjectId(review_id)},
            {"$set": {"status": ReviewStatusEnum.approved.value}}
        )
        
        return await self.get_review_by_id(review_id)
    
    async def hide_review(self, review_id: str, admin_id: int) -> ReviewResponse:
        if not ObjectId.is_valid(review_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid review ID")
        
        await self.collection.update_one(
            {"_id": ObjectId(review_id)},
            {"$set": {"status": ReviewStatusEnum.hidden.value}}
        )
        
        return await self.get_review_by_id(review_id)
    
    async def add_admin_response(self, review_id: str, message: str, admin_id: int) -> ReviewResponse:
        if not ObjectId.is_valid(review_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid review ID")
        
        admin_response = {
            "message": message,
            "respondedBy": admin_id,
            "respondedAt": datetime.utcnow()
        }
        
        await self.collection.update_one(
            {"_id": ObjectId(review_id)},
            {"$set": {"adminResponse": admin_response}}
        )
        
        return await self.get_review_by_id(review_id)
    
    async def mark_helpful(self, review_id: str) -> ReviewResponse:
        if not ObjectId.is_valid(review_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid review ID")
        
        await self.collection.update_one(
            {"_id": ObjectId(review_id)},
            {"$inc": {"helpfulCount": 1}}
        )
        
        return await self.get_review_by_id(review_id)
    
    async def get_pending_reviews(self) -> List[ReviewResponse]:
        cursor = self.collection.find({"status": ReviewStatusEnum.pending.value}).sort("reviewDate", -1)
        reviews = []
        
        async for review in cursor:
            review['id'] = str(review.pop('_id'))
            reviews.append(ReviewResponse(**review))
        
        return reviews