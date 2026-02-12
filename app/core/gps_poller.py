import asyncio
from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.orm import Session
from app.services.gps_service import GPSService
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class GPSPoller:
    """Background task to poll GPS data from MockAPI continuously"""
    
    def __init__(self, mongo_db: AsyncIOMotorDatabase, postgres_db_factory):
        self.mongo_db = mongo_db
        self.postgres_db_factory = postgres_db_factory
        self.is_running = False
        self.task = None
        self.poll_interval = 2
        self.error_count = 0
        self.max_errors = 10
        self.total_syncs = 0
        self.total_processed = 0
        self.total_skipped = 0
    
    async def start(self):
        """Start the polling task"""
        if self.is_running:
            logger.warning("GPS Poller already running")
            return
        
        self.is_running = True

        self.task = asyncio.create_task(self._poll_loop())
        
        logger.info(f"GPS Poller started (interval: {self.poll_interval}s)")
        print(f"GPS Poller started - polling every {self.poll_interval} seconds")
    
    async def stop(self):
        """Stop the polling task"""
        if not self.is_running:
            return
        
        self.is_running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        
        logger.info("GPS Poller stopped")
        print(f"GPS Poller stopped - Total syncs: {self.total_syncs}, Processed: {self.total_processed}")
    
    async def _poll_loop(self):
        """Main polling loop"""
        print(f"GPS Poller loop started - checking MockAPI every {self.poll_interval}s")
        
        while self.is_running:
            try:
                # Create a new database session for this iteration
                db = next(self.postgres_db_factory())
                
                try:
                    # Create GPS service instance
                    service = GPSService(self.mongo_db, db)
                    
                    # Sync GPS data from MockAPI
                    result = await service.sync_all_gps_data()
                    
                    # Update statistics
                    self.total_syncs += 1
                    self.total_processed += result['processed']
                    self.total_skipped += result['skipped']
                    
                    # Log summary if there were updates
                    if result['processed'] > 0 or result['errors'] > 0:
                        timestamp = datetime.now().strftime('%H:%M:%S')
                        print(f"[{timestamp}] Sync #{self.total_syncs}: "
                              f"Processed: {result['processed']}, "
                              f"⏭Skipped: {result['skipped']}, "
                              f"Errors: {result['errors']}")
                    else:
                        # Quiet mode - only show dot for no changes
                        print(f".", end="", flush=True)
                    
                    # Reset error count on success
                    self.error_count = 0
                    
                finally:
                    db.close()
                
            except Exception as e:
                self.error_count += 1
                logger.error(f"GPS Poller error ({self.error_count}/{self.max_errors}): {e}")
                print(f"\nGPS Poller error ({self.error_count}/{self.max_errors}): {e}")
                
                # Stop if too many consecutive errors
                if self.error_count >= self.max_errors:
                    logger.critical(f"GPS Poller stopped due to {self.max_errors} consecutive errors")
                    print(f"GPS Poller stopped due to {self.max_errors} consecutive errors")
                    self.is_running = False
                    break
            
            # Wait for next poll interval
            await asyncio.sleep(self.poll_interval)
    
    def set_interval(self, seconds: int):
        """
        Change polling interval (must be between 1 and 300 seconds)
        Note: Change takes effect on next poll cycle if already running
        """
        if seconds < 1:
            seconds = 1
            logger.warning("Poll interval cannot be less than 1 second. Set to 1.")
        if seconds > 300:
            seconds = 300
            logger.warning("Poll interval cannot exceed 300 seconds. Set to 300.")
        
        old_interval = self.poll_interval
        self.poll_interval = seconds
        logger.info(f"GPS Poller interval changed from {old_interval}s to {seconds}s")
        print(f"GPS Poller interval updated: {old_interval}s → {seconds}s")
    
    def get_stats(self) -> dict:
        """Get poller statistics"""
        return {
            "is_running": self.is_running,
            "poll_interval_seconds": self.poll_interval,
            "total_syncs": self.total_syncs,
            "total_processed": self.total_processed,
            "total_skipped": self.total_skipped,
            "error_count": self.error_count,
            "max_errors": self.max_errors
        }
