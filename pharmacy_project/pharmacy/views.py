from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Medicine, Supplier, Order, Notification,Customer,OrderItem,PurchaseOrder
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import LoginForm, CustomerRegistrationForm,MedicineForm,OrderForm, OrderItemForm,CustomerProfileForm,PurchaseOrderForm,SupplierForm



# Only admin (staff) can access dashboard
def is_admin(user):
    return user.is_staff

@login_required
@user_passes_test(is_admin)
def dashboard(request):
    total_medicines = Medicine.objects.count()
    low_stock_count = Medicine.objects.filter(stock__lte=Medicine.LOW_STOCK_LIMIT).count()
    total_suppliers = Supplier.objects.count()
    total_orders = Order.objects.count()
    notifications = Notification.objects.order_by('-created_at')[:5]  # latest 5 notifications

    context = {
        'total_medicines': total_medicines,
        'low_stock_count': low_stock_count,
        'total_suppliers': total_suppliers,
        'total_orders': total_orders,
        'notifications': notifications
    }

    return render(request, 'dashboard.html', context)

# ============================
# HOME / LANDING PAGE VIEW
# ============================
def home(request):
    """
    Public landing page of the pharmacy system.
    Shows features and welcome info.
    """
    return render(request, 'home.html')

# ============================
# LOGIN VIEW
# ============================
def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')  # Redirect logged-in users to dashboard

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                # Redirect based on user role
                if user.is_staff:
                    return redirect('dashboard')
                else:
                    return redirect('profile')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})


# ============================
# LOGOUT VIEW
# ============================
def user_logout(request):
    logout(request)
    return redirect('home')


# Helper decorator to allow only staff/admin
def staff_required(view_func):
    decorated_view_func = login_required(user_passes_test(lambda u: u.is_staff)(view_func))
    return decorated_view_func

# ============================
# MEDICINE LIST VIEW
# ============================
@login_required
def medicine_list(request):
    medicines = Medicine.objects.all()
    context = {
        'medicines': medicines
    }
    return render(request, 'medicine_list.html', context)


# ============================
# CREATE MEDICINE (ADMIN ONLY)
# ============================
@staff_required
def medicine_create(request):
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Medicine added successfully.")
            return redirect('medicine_list')
    else:
        form = MedicineForm()
    return render(request, 'medicine_form.html', {'form': form})


# ============================
# EDIT MEDICINE (ADMIN ONLY)
# ============================
@staff_required
def medicine_edit(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=medicine)
        if form.is_valid():
            form.save()
            messages.success(request, "Medicine updated successfully.")
            return redirect('medicine_list')
    else:
        form = MedicineForm(instance=medicine)
    return render(request, 'medicine_form.html', {'form': form})


# ============================
# DELETE MEDICINE (ADMIN ONLY)
# ============================
@staff_required
def medicine_delete(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        medicine.delete()
        messages.success(request, "Medicine deleted successfully.")
        return redirect('medicine_list')
    return render(request, 'medicine_confirm_delete.html', {'medicine': medicine})


# ============================
# NOTIFICATIONS LIST VIEW
# ============================
@login_required
def notifications_list(request):
    # Fetch all notifications, newest first
    notifications = Notification.objects.all().order_by('-created_at')
    
    # Optionally, mark all as read when viewed
    notifications.filter(is_read=False).update(is_read=True)
    
    context = {
        'notifications': notifications
    }
    return render(request, 'notifications.html', context)


# ============================
# CREATE ORDER
# ============================
@login_required
def order_create(request):
    customer = get_object_or_404(Customer, user=request.user)

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = customer
            order.total_amount = 0  # will calculate after adding items
            order.save()
            messages.success(request, "Order created successfully. Add items next.")
            return redirect('order_detail', order.id)
    else:
        form = OrderForm()

    return render(request, 'order_create.html', {'form': form})


# ============================
# ORDER DETAIL
# ============================
@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer__user=request.user)

    # Add new items if form submitted
    if request.method == "POST":
        item_form = OrderItemForm(request.POST)
        if item_form.is_valid():
            item = item_form.save(commit=False)
            item.order = order
            item.price_at_sale = item.medicine.price
            item.save()

            # Update order total
            total = sum(i.get_subtotal() for i in order.items.all())
            order.total_amount = total
            order.save()

            messages.success(request, "Item added to order.")
            return redirect('order_detail', order.id)
    else:
        item_form = OrderItemForm()

    context = {
        'order': order,
        'form': item_form
    }
    return render(request, 'order_detail.html', context)


# ============================
# ORDER LIST
# ============================
@login_required
def order_list(request):
    if request.user.is_staff:
        # Admin sees all orders
        orders = Order.objects.all().order_by('-created_at')
    else:
        # Customer sees only their orders
        customer = get_object_or_404(Customer, user=request.user)
        orders = Order.objects.filter(customer=customer).order_by('-created_at')

    context = {
        'orders': orders
    }
    return render(request, 'order_list.html', context)


# ============================
# CUSTOMER PROFILE & ORDERS
# ============================
@login_required
def profile(request):
    customer, created = Customer.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = CustomerProfileForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
    else:
        form = CustomerProfileForm(instance=customer)

    orders = Order.objects.filter(customer=customer).order_by('-created_at')

    return render(request, 'profile.html', {
        'form': form,
        'orders': orders
    })


# ============================
# HELPER TO CHECK ADMIN
# ============================
def admin_required(user):
    return user.is_staff

# ============================
# LIST PURCHASE ORDERS
# ============================
@login_required
@user_passes_test(admin_required)
def purchase_order_list(request):
    orders = PurchaseOrder.objects.all().order_by('-date')
    context = {
        'orders': orders
    }
    return render(request, 'purchase_order_list.html', context)

# ============================
# CREATE PURCHASE ORDER
# ============================
@login_required
@user_passes_test(admin_required)
def purchase_order_create(request):
    if request.method == "POST":
        form = PurchaseOrderForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Purchase order created successfully.")
            return redirect('purchase_order_list')
    else:
        form = PurchaseOrderForm()

    context = {
        'form': form
    }
    return render(request, 'purchase_order_form.html', context)



# ============================
# CUSTOMER REGISTRATION
# ============================
def register(request):
    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Optionally, create a Customer profile for the new user
            Customer.objects.create(user=user, phone='', address='')
            messages.success(request, "Registration successful. You can now log in.")
            return redirect('login')
    else:
        form = CustomerRegistrationForm()

    context = {
        'form': form
    }
    return render(request, 'register.html', context)


# ============================
# Helper to allow only admin/staff
# ============================
def admin_required(view_func):
    decorated_view_func = login_required(user_passes_test(lambda u: u.is_staff)(view_func))
    return decorated_view_func

# ============================
# Add Supplier (Admin Only)
# ============================
@admin_required
def supplier_add(request):
    if request.method == "POST":
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('supplier_list')
    else:
        form = SupplierForm()

    context = {
        'form': form
    }
    return render(request, 'supplier_form.html', context)

# ============================
# Supplier List (All Users)
# ============================
@login_required
def supplier_list(request):
    suppliers = Supplier.objects.all()
    context = {
        'suppliers': suppliers
    }
    return render(request, 'supplier_list.html', context)