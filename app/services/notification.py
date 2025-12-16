from typing import Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


async def send_email_notification(
    to_email: str,
    subject: str,
    content: str
) -> bool:
    """Send email notification using SendGrid"""
    if not settings.SENDGRID_API_KEY:
        logger.warning("SendGrid API key not configured, skipping email notification")
        return False
    
    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail
        
        message = Mail(
            from_email=settings.FROM_EMAIL,
            to_emails=to_email,
            subject=subject,
            html_content=content
        )
        
        sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
        response = sg.send(message)
        logger.info(f"Email sent to {to_email}: {response.status_code}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email: {str(e)}")
        return False


async def send_sms_notification(
    to_phone: str,
    message: str
) -> bool:
    """Send SMS notification using Twilio"""
    if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
        logger.warning("Twilio credentials not configured, skipping SMS notification")
        return False
    
    try:
        from twilio.rest import Client
        
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=message,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=to_phone
        )
        logger.info(f"SMS sent to {to_phone}: {message.sid}")
        return True
    except Exception as e:
        logger.error(f"Failed to send SMS: {str(e)}")
        return False


async def notify_new_message(
    recipient_email: str,
    recipient_phone: Optional[str],
    sender_name: str,
    message_preview: str
):
    """Send both email and SMS notifications for new messages"""
    email_subject = f"New message from {sender_name}"
    email_content = f"""
    <html>
        <body>
            <h2>You have a new message</h2>
            <p><strong>From:</strong> {sender_name}</p>
            <p><strong>Message:</strong> {message_preview[:200]}...</p>
        </body>
    </html>
    """
    
    sms_message = f"New message from {sender_name}: {message_preview[:100]}..."
    
    await send_email_notification(recipient_email, email_subject, email_content)
    
    if recipient_phone:
        await send_sms_notification(recipient_phone, sms_message)

