from django.shortcuts import render, redirect
from .models import*
from homeapp.models import*
from django.http import JsonResponse

# Create your views here.
from django.shortcuts import render
from homeapp.models import seller, login

def loadsellerhome(request):
    # Get seller ID from session (assuming you store seller_id in session during login)
    seller_id = request.session['sellerid']
    
    # If no seller_id in session, try to get from login (adjust based on your auth system)
    if not seller_id:
        # Redirect to login page
        return redirect('login')
    
    try:
        # Get seller details from database
        seller_data = seller.objects.select_related('login_id').get(id=seller_id)
        
        # Get initials for avatar
        shop_name = seller_data.shop_name
        initials = ''.join(word[0].upper() for word in shop_name.split()[:2])if shop_name else 'SC'
        
        context = {
            'seller': seller_data,
            'seller_initials': initials,
        }
        
        return render(request, 'sellerhome.html', context)
        
    except seller.DoesNotExist:
        # Handle case where seller doesn't exist
        return redirect('login')

# views.py



def add_product(request):
    seller_id = request.session.get('sellerid')
    seller_obj = seller.objects.get(id=seller_id)

    categories = Category.objects.all()

    if request.method == 'POST':
        Product.objects.create(
            seller=seller_obj,
            product_name=request.POST['product_name'],
            description=request.POST['description'],
            price=request.POST['price'],
            stock=request.POST['stock'],
            subcategory_id=request.POST['subcategory'],
            image=request.FILES.get('image'),
            status=request.POST['status']
        )
        return redirect('seller_products')

    return render(request, 'add_product.html', {
        'categories': categories,
         'seller': seller_obj
    })


def load_subcategories(request):
    category_id = request.GET.get('category_id')
    subcategories = SubCategory.objects.filter(category_id=category_id)

    data = []
    for s in subcategories:
        data.append({
            'id': s.id,
            'name': s.sub_name   # ✅ CORRECT FIELD
        })

    return JsonResponse(data, safe=False)

def seller_products(request):
    seller_id = request.session.get('sellerid')
    sellerdata = seller.objects.get(id=seller_id)

    products = Product.objects.filter(seller=sellerdata)

    return render(request, 'my_products.html', {
        'products': products,
        'seller': sellerdata
    })
def edit_product(request, id):
    product = Product.objects.get(id=id)

    # 🔹 load all categories
    categories = Category.objects.all()

    # 🔹 load subcategories related to product's category
    subcategories = SubCategory.objects.filter(
        category=product.subcategory.category
    )
    seller_id = request.session.get('sellerid')
    seller_obj = seller.objects.get(id=seller_id)

    if request.method == 'POST':
        product.product_name = request.POST['product_name']
        product.description = request.POST['description']
        product.price = request.POST['price']
        product.stock = request.POST['stock']
        product.status = request.POST['status']
        product.subcategory_id = request.POST['subcategory']

        if 'image' in request.FILES:
            product.image = request.FILES['image']

        product.save()
        return redirect('seller_products')

    return render(request, 'edit_product.html', {
        'product': product,
        'categories': categories,
        'subcategories': subcategories,
        'seller': seller_obj
    })

def delete_product(request, id):
    Product.objects.filter(id=id).delete()
    return redirect('seller_products')



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.db import transaction
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from datetime import date
from decimal import Decimal
from homeapp.models import seller, customer
from userapp.models import tbl_ordermaster, tbl_order, tbl_deliveryaddress, TblPayment
from .models import Product

def seller_orders(request):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        messages.error(request, 'Please login as seller')
        return redirect('seller_login')
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        messages.error(request, 'Seller not found')
        return redirect('seller_login')
    
    # Get all products for this seller
    seller_products = Product.objects.filter(seller=seller_obj)
    
    # Get all order items for seller's products
    order_items = tbl_order.objects.filter(
        product__in=seller_products
    ).select_related(
        'product', 
        'ordermaster__customer',
        'ordermaster__deliveryaddress'
    ).order_by('-ordermaster__created_at')
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter and status_filter != 'all':
        order_items = order_items.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(order_items, 10)  # Show 10 items per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get statistics
    total_orders = order_items.count()
    pending_orders = order_items.filter(status='pending').count()
    delivered_orders = order_items.filter(status='delivered').count()
    cancelled_orders = order_items.filter(status='cancelled').count()
    
    # Calculate total revenue (only delivered orders)
    total_revenue = sum(
        item.itemprice * item.quantity 
        for item in order_items.filter(status='delivered')
    )
    
    context = {
        'order_items': page_obj,
        'seller': seller_obj,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'delivered_orders': delivered_orders,
        'cancelled_orders': cancelled_orders,
        'total_revenue': total_revenue,
        'status_filter': status_filter,
    }
    
    return render(request, 'seller_orders.html', context)

def seller_order_detail(request, order_item_id):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        messages.error(request, 'Please login as seller')
        return redirect('seller_login')
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        messages.error(request, 'Seller not found')
        return redirect('seller_login')
    
    # Get the specific order item
    order_item = get_object_or_404(
        tbl_order.objects.select_related(
            'product',
            'ordermaster__customer',
            'ordermaster__deliveryaddress'
        ),
        id=order_item_id,
        product__seller=seller_obj
    )
    
    # Get payment details
    try:
        payment = TblPayment.objects.get(ordermaster=order_item.ordermaster)
    except TblPayment.DoesNotExist:
        payment = None
    
    context = {
        'order_item': order_item,
        'payment': payment,
        'seller': seller_obj,
    }
    
    return render(request, 'seller_order_detail.html', context)

@require_POST
def update_order_status(request, order_item_id):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        return JsonResponse({'success': False, 'error': 'Please login as seller'})
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Seller not found'})
    
    # Get the order item
    order_item = get_object_or_404(
        tbl_order,
        id=order_item_id,
        product__seller=seller_obj
    )
    
    new_status = request.POST.get('status')
    
    if new_status not in ['pending', 'shipped', 'delivered', 'cancelled']:
        return JsonResponse({'success': False, 'error': 'Invalid status'})
    
    # Validate status transition
    if order_item.status == 'delivered':
        return JsonResponse({'success': False, 'error': 'Cannot change delivered order'})
    
    if order_item.status == 'cancelled':
        return JsonResponse({'success': False, 'error': 'Order is already cancelled'})
    
    try:
        with transaction.atomic():
            old_status = order_item.status
            order_item.status = new_status
            order_item.save()
            
            # If cancelling, restore stock
            if new_status == 'cancelled' and old_status != 'cancelled':
                order_item.product.stock += order_item.quantity
                order_item.product.save()
            
            # If status changed to delivered, update payment status to completed
            if new_status == 'delivered':
                # Get the payment record for this order
                try:
                    payment = TblPayment.objects.get(ordermaster=order_item.ordermaster)
                    payment.payment_status = 'completed'
                    payment.save()
                except TblPayment.DoesNotExist:
                    # If payment record doesn't exist, log or handle as needed
                    pass
            
            return JsonResponse({
                'success': True,
                'message': f'Order status updated to {new_status}',
                'new_status': new_status
            })
            
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})
    


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from homeapp.models import seller
from .models import tbl_customimages

def seller_custom_images(request):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        messages.error(request, 'Please login as seller')
        return redirect('seller_login')
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        messages.error(request, 'Seller not found')
        return redirect('seller_login')
    
    # Get all custom images for this seller (ordered by ID as fallback)
    custom_images = tbl_customimages.objects.filter(
        seller=seller_obj
    ).order_by('-id')  # Using -id as ordering since no created_at field
    
    # Pagination
    paginator = Paginator(custom_images, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'custom_images': page_obj,
        'seller': seller_obj,
        'total_images': custom_images.count(),
    }
    
    return render(request, 'seller_custom_images.html', context)

def add_custom_image(request):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        messages.error(request, 'Please login as seller')
        return redirect('seller_login')
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        messages.error(request, 'Seller not found')
        return redirect('seller_login')
    
    if request.method == 'POST':
        description = request.POST.get('description')
        image = request.FILES.get('image')
        
        if not description:
            messages.error(request, 'Please provide a description')
            return redirect('add_custom_image')
        
        if not image:
            messages.error(request, 'Please select an image')
            return redirect('add_custom_image')
        
        # Create new custom image
        custom_image = tbl_customimages.objects.create(
            seller=seller_obj,
            images_path=image,
            description=description
        )
        
        messages.success(request, 'Custom image added successfully!')
        return redirect('seller_custom_images')
    
    return render(request, 'add_custom_image.html', {'seller': seller_obj})

@require_POST
def delete_custom_image(request, image_id):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        return JsonResponse({'success': False, 'error': 'Please login as seller'})
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Seller not found'})
    
    # Get the custom image
    custom_image = get_object_or_404(
        tbl_customimages, 
        id=image_id, 
        seller=seller_obj,    )
    
    try:
        # Delete the image file from storage
        if custom_image.images_path:
            custom_image.images_path.delete()
        
        # Delete the database record
        custom_image.delete()
        
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})




from userapp.models import tbl_customrequest, tbl_deliveryaddress

def seller_custom_requests(request):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        messages.error(request, 'Please login as seller')
        return redirect('seller_login')
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        messages.error(request, 'Seller not found')
        return redirect('seller_login')
    
    # Get all custom requests for this seller
    custom_requests = tbl_customrequest.objects.filter(
        sellerid=seller_obj
    ).select_related('customer', 'deliveryaddress').order_by('-created_at')
    
    # Filter by status
    status_filter = request.GET.get('status')
    if status_filter and status_filter != 'all':
        custom_requests = custom_requests.filter(status=status_filter)
    
    # Statistics
    total_requests = custom_requests.count()
    pending_requests = custom_requests.filter(status='requested').count()
    accepted_requests = custom_requests.filter(status='accepted').count()
    completed_requests = custom_requests.filter(status='completed').count()
    
    # Pagination
    paginator = Paginator(custom_requests, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'custom_requests': page_obj,
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'accepted_requests': accepted_requests,
        'completed_requests': completed_requests,
        'status_filter': status_filter,
        'seller': seller_obj,
    }
    
    return render(request, 'seller_custom_requests.html', context)

def seller_custom_request_detail(request, request_id):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        messages.error(request, 'Please login as seller')
        return redirect('seller_login')
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        messages.error(request, 'Seller not found')
        return redirect('seller_login')
    
    # Get custom request
    custom_request = get_object_or_404(
        tbl_customrequest.objects.select_related('customer', 'deliveryaddress'),
        id=request_id,
        sellerid=seller_obj,
    )
    
    context = {
        'request': custom_request,
        'seller': seller_obj,
    }
    return render(request, 'seller_custom_request_detail.html', context)

@require_POST
def accept_custom_request(request, request_id):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        return JsonResponse({'success': False, 'error': 'Please login as seller'})
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Seller not found'})
    
    # Get custom request
    custom_request = get_object_or_404(
        tbl_customrequest,
        id=request_id,
        sellerid=seller_obj,
    )
    
    # Check if request can be accepted
    if custom_request.status != 'requested':
        return JsonResponse({'success': False, 'error': 'Request cannot be accepted at this stage'})
    
    # Get amount from POST
    amount = request.POST.get('amount')
    
    if not amount:
        return JsonResponse({'success': False, 'error': 'Please provide an amount'})
    
    try:
        amount = float(amount)
        if amount <= 0:
            return JsonResponse({'success': False, 'error': 'Amount must be greater than 0'})
    except ValueError:
        return JsonResponse({'success': False, 'error': 'Invalid amount format'})
    
    try:
        custom_request.status = 'accepted'
        custom_request.amount = amount
        custom_request.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Request accepted successfully with amount ${amount}'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@require_POST
def reject_custom_request(request, request_id):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        return JsonResponse({'success': False, 'error': 'Please login as seller'})
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Seller not found'})
    
    # Get custom request
    custom_request = get_object_or_404(
        tbl_customrequest,
        id=request_id,
        sellerid=seller_obj,
    )
    
    # Check if request can be rejected
    if custom_request.status != 'requested':
        return JsonResponse({'success': False, 'error': 'Request cannot be rejected at this stage'})
    
    try:
        custom_request.status = 'rejected'
        custom_request.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Request rejected successfully'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@require_POST
def update_request_status(request, request_id):
    # Get seller ID from session
    seller_id = request.session.get('sellerid')
    if not seller_id:
        return JsonResponse({'success': False, 'error': 'Please login as seller'})
    
    try:
        seller_obj = seller.objects.get(id=seller_id)
    except seller.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Seller not found'})
    
    # Get custom request
    custom_request = get_object_or_404(
        tbl_customrequest,
        id=request_id,
        sellerid=seller_obj,
    )
    
    new_status = request.POST.get('status')
    
    if new_status not in ['in_progress', 'completed', 'cancelled']:
        return JsonResponse({'success': False, 'error': 'Invalid status'})
    
    # Validate status transition
    if custom_request.status == 'completed':
        return JsonResponse({'success': False, 'error': 'Request is already completed'})
    
    if custom_request.status == 'cancelled':
        return JsonResponse({'success': False, 'error': 'Request is cancelled'})
    
    try:
        custom_request.status = new_status
        custom_request.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Request status updated to {new_status}',
            'new_status': new_status
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})
    

from django.shortcuts import render, redirect
from django.contrib import messages
from homeapp.models import seller, login
from django.views.decorators.csrf import csrf_exempt
import os
from django.conf import settings

from django.shortcuts import render
from django.db.models import Sum, Count, Q
from datetime import datetime, timedelta
from homeapp.models import seller
from sellerapp.models import Product, tbl_customimages
from userapp.models import tbl_order, tbl_ordermaster, tbl_customrequest
from decimal import Decimal

def loadsellerhome(request):
    # Get seller ID from session
    seller_id =  request.session['sellerid']
    
    if not seller_id:
        return redirect('login')
    
    try:
        seller_data = seller.objects.get(id=seller_id)
        
        # Get products count
        total_products = Product.objects.filter(seller=seller_data).count()
        active_products = Product.objects.filter(seller=seller_data, status='ACTIVE').count()
        
        # Get orders
        orders = tbl_order.objects.filter(product__seller=seller_data)
        total_orders = orders.count()
        pending_orders = orders.filter(status='pending').count()
        
        # Calculate revenue
        delivered_orders = orders.filter(status='delivered')
        total_revenue = delivered_orders.aggregate(
            total=Sum('itemprice')
        )['total'] or Decimal('0')
        
        # Monthly revenue
        thirty_days_ago = datetime.now() - timedelta(days=30)
        monthly_orders = delivered_orders.filter(
            ordermaster__created_at__gte=thirty_days_ago
        )
        monthly_revenue = monthly_orders.aggregate(
            total=Sum('itemprice')
        )['total'] or Decimal('0')
        
        # Custom requests
        custom_requests = tbl_customrequest.objects.filter(sellerid=seller_data)
        pending_requests = custom_requests.filter(status='requested').count()
        
        # Recent orders (last 5)
        recent_orders = orders.select_related(
            'product', 'ordermaster', 'ordermaster__customer'
        ).order_by('-ordermaster__created_at')[:5]
        
        # Recent products (last 5)
        recent_products = Product.objects.filter(
            seller=seller_data
        ).order_by('-created_at')[:5]
        
        # Recent custom requests (last 5)
        recent_requests = custom_requests.select_related(
            'customer'
        ).order_by('-created_at')[:5]
        
        # Custom images
        custom_images = tbl_customimages.objects.filter(seller=seller_data).order_by('-id')[:4]
        
        # Get initials for avatar
        initials = ''.join(word[0].upper() for word in seller_data.shop_name.split()[:2]) if seller_data.shop_name else 'SC'
        
        context = {
            'seller': seller_data,
            'seller_initials': initials,
            'total_products': total_products,
            'active_products': active_products,
            'total_orders': total_orders,
            'pending_orders': pending_orders,
            'total_revenue': total_revenue,
            'monthly_revenue': monthly_revenue,
            'pending_requests': pending_requests,
            'recent_orders': recent_orders,
            'recent_products': recent_products,
            'recent_requests': recent_requests,
            'custom_images': custom_images,
        }
        
        return render(request, 'seller_dashboard.html', context)
        
    except seller.DoesNotExist:
        return redirect('login')











def seller_profile_edit(request):
    seller_id = request.session.get('sellerid')
    
    if not seller_id:
        messages.error(request, 'Please login to continue')
        return redirect('login')
    
    try:
        seller_data = seller.objects.get(id=seller_id)
        login_data = seller_data.login_id
        
        # Handle profile update
        if request.method == 'POST':
            if 'update_profile' in request.POST:
                # Update shop information
                seller_data.shop_name = request.POST.get('shop_name')
                seller_data.bio = request.POST.get('bio')
                seller_data.phone = request.POST.get('phone')
                
                # Update customization preference
                seller_data.customization = 'customization' in request.POST
                
                # Handle profile image upload
                if 'profile_image' in request.FILES:
                    # Delete old image if exists
                    if seller_data.profile_image:
                        old_image_path = os.path.join(settings.MEDIA_ROOT, str(seller_data.profile_image))
                        if os.path.exists(old_image_path):
                            os.remove(old_image_path)
                    
                    seller_data.profile_image = request.FILES['profile_image']
                
                # Handle banner image upload
                if 'banner_image' in request.FILES:
                    # Delete old banner if exists
                    if seller_data.banner_image:
                        old_banner_path = os.path.join(settings.MEDIA_ROOT, str(seller_data.banner_image))
                        if os.path.exists(old_banner_path):
                            os.remove(old_banner_path)
                    
                    seller_data.banner_image = request.FILES['banner_image']
                
                seller_data.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('seller_profile_edit')
            
            # Handle password change
            elif 'change_password' in request.POST:
                current_password = request.POST.get('current_password')
                new_password = request.POST.get('new_password')
                confirm_password = request.POST.get('confirm_password')
                
                # Verify current password
                if login_data.password != current_password:
                    messages.error(request, 'Current password is incorrect!')
                    return redirect('seller_profile_edit')
                
                # Check if new passwords match
                if new_password != confirm_password:
                    messages.error(request, 'New passwords do not match!')
                    return redirect('seller_profile_edit')
                
                # Check password length
                if len(new_password) < 6:
                    messages.error(request, 'Password must be at least 6 characters long!')
                    return redirect('seller_profile_edit')
                
                # Update password
                login_data.password = new_password
                login_data.save()
                
                messages.success(request, 'Password changed successfully!')
                return redirect('seller_profile_edit')
        
        # Get initials for avatar
        initials = ''.join(word[0].upper() for word in seller_data.shop_name.split()[:2]) if seller_data.shop_name else 'SC'
        
        context = {
            'seller': seller_data,
            'seller_initials': initials,
        }
        
        return render(request, 'profile_edit.html', context)
        
    except seller.DoesNotExist:
        messages.error(request, 'Seller not found')
        return redirect('login') 