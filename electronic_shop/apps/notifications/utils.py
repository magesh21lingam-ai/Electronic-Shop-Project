# apps/products/utils.py or apps/notifications/utils.py
from django.conf import settings
from django.core.mail import send_mail
from twilio.rest import Client
from apps.notifications.models import Notification

def send_low_stock_alert(product):
    supplier = product.supplier

    if not supplier:
        print("No supplier assigned to this product")
        return

    message_text = f"""
Low Stock Alert

Product: {product.name}
Current Stock: {product.stock}
Minimum Stock: {product.min_stock}

Please restock the product.
"""

    # Create Notification record
    Notification.objects.create(
        message=message_text,
        phone=supplier.phone,
        status="pending"
    )

    # Send Email
    try:
        send_mail(
            subject="Low Stock Alert",
            message=message_text,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[supplier.email],
            fail_silently=False
        )
        print("Low stock email sent")
    except Exception as e:
        print("Email failed:", e)

    # Send SMS via Twilio
    try:
        client = Client(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_AUTH_TOKEN
        )
        client.messages.create(
            body=f"Low stock: {product.name} ({product.stock} left)",
            from_=settings.TWILIO_PHONE,
            to=supplier.phone
        )
        print("SMS sent")
        # Update Notification status
        Notification.objects.filter(phone=supplier.phone, message=message_text).update(status="sent")
    except Exception as e:
        print("SMS failed:", e)
        Notification.objects.filter(phone=supplier.phone, message=message_text).update(status="failed")