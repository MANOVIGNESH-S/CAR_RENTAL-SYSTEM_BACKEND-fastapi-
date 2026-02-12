import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from app.core.config import settings


class EmailService:
    def __init__(self):
        template_dir = Path(__file__).parent.parent / "templates"
        self.jinja_env = Environment(loader=FileSystemLoader(str(template_dir)))
    
    async def send_email(self, to_email: str, subject: str, html_content: str) -> bool:
        if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
            print(f"⚠️ SMTP not configured")
            return False
        
        try:
            print(f" Sending email to {to_email}...")
            print(f"   From: {settings.SMTP_FROM}")
            print(f"   SMTP: {settings.SMTP_HOST}:{settings.SMTP_PORT}")
            print(f"   User: {settings.SMTP_USER}")
            
            msg = MIMEMultipart('alternative')
            msg['From'] = settings.SMTP_FROM
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(html_content, 'html'))
            
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.set_debuglevel(1)
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            
            print(f" Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            print(f" Email failed: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    async def send_payment_success_email(self, to_email: str, user_name: str, payment_id: str, booking_id: str, amount: float, payment_method: str, transaction_id: str, payment_date: str, deeplink: str):
        html = self.jinja_env.get_template('notification.html').render(
            user_name=user_name,
            type="payment_success",
            title="Payment Successful",
            message=f"Payment of ₹{amount:.2f} received for booking {booking_id}",
            metadata={"paymentId": payment_id, "bookingId": booking_id, "amount": amount},
            frontend_url=settings.FRONTEND_URL
        )
        await self.send_email(to_email, f" Payment Successful - ₹{amount:.2f}", html)
    
    async def send_booking_confirmed_email(self, to_email: str, user_name: str, booking_id: str, vehicle_name: str, start_date: str, total_amount: float, deeplink: str):
        html = self.jinja_env.get_template('notification.html').render(
            user_name=user_name,
            type="booking_confirmed",
            title="Booking Confirmed",
            message=f"Your booking for {vehicle_name} has been confirmed",
            metadata={"bookingId": booking_id, "vehicleName": vehicle_name, "startDate": start_date, "totalAmount": total_amount},
            frontend_url=settings.FRONTEND_URL
        )
        await self.send_email(to_email, f"🎉 Booking Confirmed - {booking_id}", html)
    
    async def send_payment_failed_email(self, to_email: str, user_name: str, booking_id: str, amount: float, reason: str, deeplink: str):
        html = self.jinja_env.get_template('notification.html').render(
            user_name=user_name,
            type="payment_failed",
            title="Payment Failed",
            message=f"Payment of ₹{amount:.2f} failed. Reason: {reason}",
            metadata={"bookingId": booking_id, "amount": amount, "reason": reason},
            frontend_url=settings.FRONTEND_URL
        )
        await self.send_email(to_email, f" Payment Failed - {booking_id}", html)
    
    async def send_booking_cancelled_email(self, to_email: str, user_name: str, booking_id: str, refund_amount: float, cancellation_reason: str, deeplink: str):
        html = self.jinja_env.get_template('notification.html').render(
            user_name=user_name,
            type="booking_cancelled",
            title="Booking Cancelled",
            message=f"Booking {booking_id} cancelled. Refund: ₹{refund_amount:.2f}",
            metadata={"bookingId": booking_id, "refundAmount": refund_amount, "reason": cancellation_reason},
            frontend_url=settings.FRONTEND_URL
        )
        await self.send_email(to_email, f"⚠️ Booking Cancelled - {booking_id}", html)