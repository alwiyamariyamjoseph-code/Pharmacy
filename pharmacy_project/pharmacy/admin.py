from django.contrib import admin
from .models import (
    Supplier,
    PurchaseOrder,
    Medicine,
    Customer,
    Order,
    OrderItem,
    Notification
)

# =========================
# SUPPLIER ADMIN
# =========================
@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'balance_due')
    search_fields = ('name', 'phone', 'email')
    list_filter = ('name',)
    ordering = ('name',)


# =========================
# PURCHASE ORDER ADMIN
# =========================
@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'supplier', 'date', 'total_amount', 'is_paid')
    list_filter = ('is_paid', 'date')
    search_fields = ('supplier__name',)
    ordering = ('-date',)


# =========================
# MEDICINE ADMIN
# =========================
@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'price',
        'stock',
        'expiry_date',
        'supplier',
        'low_stock_status',
        'expiry_status'
    )
    list_filter = ('supplier', 'expiry_date')
    search_fields = ('name',)
    ordering = ('name',)
    list_editable = ('price', 'stock')

    def low_stock_status(self, obj):
        return obj.is_low_stock()
    low_stock_status.boolean = True
    low_stock_status.short_description = 'Low Stock'

    def expiry_status(self, obj):
        return obj.is_expired()
    expiry_status.boolean = True
    expiry_status.short_description = 'Expired'


# =========================
# CUSTOMER ADMIN
# =========================
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'loyalty_points')
    search_fields = ('user__username', 'phone')
    ordering = ('user__username',)


# =========================
# ORDER ITEM INLINE
# =========================
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('price_at_sale',)


# =========================
# ORDER ADMIN
# ======================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer',
        'created_at',
        'total_amount',
    )
    list_filter = ('created_at',)
    search_fields = ('customer__user__username',)
    ordering = ('-created_at',)
    inlines = [OrderItemInline]
    readonly_fields = ('created_at', 'total_amount')


# =========================
# NOTIFICATION ADMIN
# =========================
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('message', 'notification_type', 'created_at', 'is_read')
    list_filter = ('notification_type', 'is_read')
    search_fields = ('message',)
    ordering = ('-created_at',)
    readonly_fields = ('message', 'notification_type', 'created_at')


