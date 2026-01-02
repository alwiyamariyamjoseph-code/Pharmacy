from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.utils import timezone

from .models import Medicine, Order, Notification


# ==============================
# LOW STOCK NOTIFICATION
# ==============================
@receiver(post_save, sender=Medicine)
def low_stock_alert(sender, instance, **kwargs):
    if instance.stock <= instance.LOW_STOCK_LIMIT:
        # Prevent duplicate notifications
        exists = Notification.objects.filter(
            message__icontains=instance.name,
            notification_type='LOW_STOCK',
            is_read=False
        ).exists()

        if not exists:
            Notification.objects.create(
                message=f"Low stock alert: {instance.name} (Only {instance.stock} left)",
                notification_type='LOW_STOCK'
            )

            send_mail(
                subject='Low Stock Alert',
                message=f'{instance.name} stock is low. Only {instance.stock} left.',
                from_email='admin@pharmacy.com',
                recipient_list=['admin@pharmacy.com'],
                fail_silently=True
            )


# ==============================
# EXPIRY NOTIFICATION
# ==============================
@receiver(post_save, sender=Medicine)
def expiry_alert(sender, instance, **kwargs):
    if instance.expiry_date <= timezone.now().date():
        exists = Notification.objects.filter(
            message__icontains=instance.name,
            notification_type='EXPIRY',
            is_read=False
        ).exists()

        if not exists:
            Notification.objects.create(
                message=f"Expired medicine alert: {instance.name}",
                notification_type='EXPIRY'
            )


# ==============================
# ORDER CONFIRMATION
# ==============================
@receiver(post_save, sender=Order)
def order_notification(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            message=f"New order placed (Order #{instance.id})",
            notification_type='ORDER'
        )
