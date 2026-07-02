import json
import datetime
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Q

from .models import Product, Order, OrderItem, ShippingAddress

def store(request):
    # Search and Filter
    query = request.GET.get('q', '')
    selected_category = request.GET.get('category', '')
    
    products = Product.objects.all()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    if selected_category:
        products = products.filter(category=selected_category)
        
    categories = Product.objects.values_list('category', flat=True).distinct()
    
    # Cart items count for navbar
    if request.user.is_authenticated:
        order, created = Order.objects.get_or_create(customer=request.user, complete=False)
        cart_items = order.get_cart_items
    else:
        cart_items = 0
        
    context = {
        'products': products,
        'cart_items': cart_items,
        'categories': categories,
        'query': query,
        'selected_category': selected_category
    }
    return render(request, 'store/store.html', context)

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    # Cart items count for navbar
    if request.user.is_authenticated:
        order, created = Order.objects.get_or_create(customer=request.user, complete=False)
        cart_items = order.get_cart_items
    else:
        cart_items = 0
        
    context = {
        'product': product,
        'cart_items': cart_items
    }
    return render(request, 'store/product_detail.html', context)

@login_required(login_url='login')
def cart_view(request):
    order, created = Order.objects.get_or_create(customer=request.user, complete=False)
    items = order.orderitem_set.all().order_by('date_added')
    cart_items = order.get_cart_items
    
    context = {
        'items': items,
        'order': order,
        'cart_items': cart_items
    }
    return render(request, 'store/cart.html', context)

@login_required(login_url='login')
def checkout_view(request):
    order, created = Order.objects.get_or_create(customer=request.user, complete=False)
    items = order.orderitem_set.all()
    cart_items = order.get_cart_items
    
    if cart_items == 0:
        messages.warning(request, "Your cart is empty! Add products before checking out.")
        return redirect('store')
        
    context = {
        'items': items,
        'order': order,
        'cart_items': cart_items
    }
    return render(request, 'store/checkout.html', context)

def update_item(request):
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'unauthorized', 'message': 'Please log in to add items to cart.'}, status=401)
        
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_id = data.get('productId')
            action = data.get('action')
            
            product = Product.objects.get(id=product_id)
            order, created = Order.objects.get_or_create(customer=request.user, complete=False)
            order_item, created = OrderItem.objects.get_or_create(order=order, product=product)
            
            if action == 'add':
                order_item.quantity += 1
            elif action == 'remove':
                order_item.quantity -= 1
            elif action == 'delete':
                order_item.quantity = 0
                
            order_item.save()
            
            # If quantity is 0 or less, delete the order item
            item_id = order_item.id
            quantity = order_item.quantity
            item_total = order_item.get_total
            
            if order_item.quantity <= 0:
                order_item.delete()
                quantity = 0
                item_total = 0
                
            return JsonResponse({
                'status': 'success',
                'message': f"Cart updated for {product.name}",
                'cart_items': order.get_cart_items,
                'item_quantity': quantity,
                'item_total': item_total,
                'cart_total': order.get_cart_total
            })
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
            
    return JsonResponse({'status': 'bad_request', 'message': 'Only POST is supported'}, status=400)

def process_order(request):
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'unauthorized', 'message': 'Please log in to complete purchase.'}, status=401)
        
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            shipping_info = data.get('shipping')
            
            if not shipping_info:
                return JsonResponse({'status': 'error', 'message': 'Shipping details are missing'}, status=400)
                
            order = Order.objects.get(customer=request.user, complete=False)
            
            # Check if order actually has items
            if order.get_cart_items == 0:
                return JsonResponse({'status': 'error', 'message': 'Cannot process an empty order'}, status=400)
                
            transaction_id = datetime.datetime.now().timestamp()
            order.transaction_id = str(int(transaction_id))
            order.complete = True
            order.save()
            
            ShippingAddress.objects.create(
                customer=request.user,
                order=order,
                address=shipping_info.get('address'),
                city=shipping_info.get('city'),
                state=shipping_info.get('state'),
                zipcode=shipping_info.get('zipcode')
            )
            
            return JsonResponse({
                'status': 'success',
                'message': 'Order processed successfully!',
                'redirect_url': '/orders/'
            })
            
        except Order.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Active order not found'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
            
    return JsonResponse({'status': 'bad_request', 'message': 'Only POST is supported'}, status=400)

def register_user(request):
    if request.user.is_authenticated:
        return redirect('store')
        
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Registration successful! Welcome to the store, {user.username}.")
            return redirect('store')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = UserCreationForm()
        
    return render(request, 'store/register.html', {'form': form})

def login_user(request):
    if request.user.is_authenticated:
        return redirect('store')
        
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Logged in successfully. Welcome back, {user.username}!")
            # Handle redirect to previous page
            next_url = request.GET.get('next', 'store')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = AuthenticationForm()
        
    return render(request, 'store/login.html', {'form': form})

def logout_user(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('store')

@login_required(login_url='login')
def order_history(request):
    orders = Order.objects.filter(customer=request.user, complete=True).order_by('-date_ordered')
    cart_items = 0
    if request.user.is_authenticated:
        # Show items in current cart for navbar
        active_order, created = Order.objects.get_or_create(customer=request.user, complete=False)
        cart_items = active_order.get_cart_items
        
    context = {
        'orders': orders,
        'cart_items': cart_items
    }
    return render(request, 'store/orders.html', context)
