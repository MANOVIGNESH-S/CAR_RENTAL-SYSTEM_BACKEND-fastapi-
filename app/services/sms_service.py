from app.core.config import settings


class SMSService:
    def __init__(self):
        pass
    
    async def send_sms(self, to_phone: str, message: str) -> bool:
        if not settings.NOTIFICATION_SMS_ENABLED:
            print(f"📱 SMS disabled. Would send to {to_phone}: {message}")
            return False
        
        print(f"⚠️ SMS not configured. Skipping: {to_phone}")
        return False