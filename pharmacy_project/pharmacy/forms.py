from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import (
    Supplier,
    PurchaseOrder,
    Medicine,
    Customer,
    Order,
    OrderItem
)

# ============================
# AUTHENTICATION FORMS
# ============================
class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )


class CustomerRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


# ============================
# SUPPLIER & PURCHASE ORDER
# ============================
class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ['name', 'phone', 'email', 'address']


class PurchaseOrderForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrder
        fields = ['supplier', 'total_amount', 'is_paid']


# ============================
# MEDICINE FORM (ADMIN ONLY)
# ============================
class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ['name', 'price', 'stock', 'expiry_date', 'supplier']
        widgets = {
            'expiry_date': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            )
        }

    def clean_expiry_date(self):
        expiry = self.cleaned_data['expiry_date']
        if expiry <= timezone.now().date():
            raise forms.ValidationError("Expiry date must be in the future.")
        return expiry

    def clean_stock(self):
        stock = self.cleaned_data['stock']
        if stock < 0:
            raise forms.ValidationError("Stock cannot be negative.")
        return stock


# ============================
# CUSTOMER PROFILE FORM
# ============================
class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['phone', 'address']


# ============================
# ORDER & ORDER ITEMS
# ============================
class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer']   # total_amount is auto-calculated


class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['medicine', 'quantity']

    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']
        if quantity <= 0:
            raise forms.ValidationError("Quantity must be greater than zero.")
        return quantity
