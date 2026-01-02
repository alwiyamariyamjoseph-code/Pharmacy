from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# =========================
# SUPPLIER / VENDOR MODULE
# =========================
class Supplier(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()
    balance_due = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return self.name


class PurchaseOrder(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)

    def __str__(self):
        return f"PO-{self.id} ({self.supplier.name})"


# =========================
# MEDICINE MANAGEMENT
# =========================
class Medicine(models.Model):
    name = models.CharField(max_length=150)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField()
    expiry_date = models.DateField()
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True)

    LOW_STOCK_LIMIT = 10

    def is_low_stock(self):
        return self.stock <= self.LOW_STOCK_LIMIT

    def is_expired(self):
        return self.expiry_date < timezone.now().date()

    def __str__(self):
        return self.name


# =========================
# CUSTOMER MODULE
# =========================
class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    loyalty_points = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.user.username


# =========================
# ORDER & SALES MODULE
# =========================
class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer}"




class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price_at_sale = models.DecimalField(max_digits=8, decimal_places=2)

    def get_subtotal(self):
        return self.quantity * self.price_at_sale


# =========================
# NOTIFICATION SYSTEM
# =========================
class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('LOW_STOCK', 'Low Stock'),
        ('EXPIRY', 'Expiry Alert'),
        ('ORDER', 'Order Confirmation'),
    )

    message = models.CharField(max_length=255)
    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return self.message

