from django.shortcuts import render, redirect,get_object_or_404
from .forms import CategoryForm
from .models import Category

# Create your views here.
def loadadminhome(request):
    return render(request,'adminhome.html')




def admin_add_category(request):
    form = CategoryForm()
    categories = Category.objects.all()

    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.status = 'ACTIVE'
            category.save()
            return redirect('admin_add_category')

    return render(request, 'admincategory.html', {
        'form': form,
        'categories': categories
    })


def admin_edit_category(request, id):
    category = get_object_or_404(Category, id=id)
    form = CategoryForm(instance=category)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('admin_add_category')

    return render(request, 'admincategory.html', {
        'form': form,
        'categories': Category.objects.all(),
        'edit_mode': True,
        'edit_id': id
    })


def admin_delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    category.delete()
    return redirect('admin_add_category')


def admin_toggle_category_status(request, id):
    category = get_object_or_404(Category, id=id)
    category.status = 'INACTIVE' if category.status == 'ACTIVE' else 'ACTIVE'
    category.save()
    return redirect('admin_add_category')



from .models import SubCategory
from .forms import SubCategoryForm

def admin_add_subcategory(request):
    form = SubCategoryForm()
    subcategories = SubCategory.objects.all()
    categories = Category.objects.all()
    if request.method == 'POST':
        form = SubCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_add_subcategory')

    return render(request, 'adminsubcategory.html', {
        'form': form,
        'subcategories': subcategories,
        'categories': categories
    })


def admin_edit_subcategory(request, id):
    subcategory = get_object_or_404(SubCategory, id=id)
    form = SubCategoryForm(instance=subcategory)

    if request.method == 'POST':
        form = SubCategoryForm(request.POST, instance=subcategory)
        if form.is_valid():
            form.save()
            return redirect('admin_add_subcategory')

    return render(request, 'adminsubcategory.html', {
        'form': form,
        'subcategories': SubCategory.objects.all(),
        'edit_mode': True
    })


def admin_delete_subcategory(request, id):
    subcategory = get_object_or_404(SubCategory, id=id)
    subcategory.delete()
    return redirect('admin_add_subcategory')





from homeapp.models import seller
from sellerapp.models import*
def admin_seller_approval(request):
    sellers = seller.objects.all()
    return render(request, 'admin_seller_approval.html', {
        'sellers': sellers
    })


def approve_seller(request, id):
    sel = get_object_or_404(seller, id=id)
    sel.approval_status = 'APPROVED'
    sel.save()
    return redirect('admin_seller_approval')


def reject_seller(request, id):
    sel = get_object_or_404(seller, id=id)
    sel.approval_status = 'REJECTED'
    sel.save()
    return redirect('admin_seller_approval')
def get_seller_details(request, id):
    sel = get_object_or_404(seller, id=id)
    
    # Get seller statistics
    total_products = Product.objects.filter(seller=sel).count()
    active_products = Product.objects.filter(seller=sel, status='ACTIVE').count()
    
    # Get order statistics
    orders = tbl_order.objects.filter(product__seller=sel)
    total_orders = orders.count()
    total_revenue = orders.aggregate(Sum('itemprice'))['itemprice__sum'] or 0
    
    # Get product images
    product_images = Product.objects.filter(seller=sel).exclude(image='')[:5]
    custom_images = tbl_customimages.objects.filter(seller=sel)[:5]
    
    # Get reviews for seller's products
    reviews = tbl_review.objects.filter(product__seller=sel)
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    total_reviews = reviews.count()
    
    # Set seller in session when viewing details
    request.session['sellerid'] = sel.id
    
    data = {
        'seller': {
            'id': sel.id,
            'shop_name': sel.shop_name,
            'email': sel.login_id.email,
            'phone': sel.phone,
            'bio': sel.bio,
            'joined_at': sel.joined_at.strftime('%d %B %Y'),
            'approval_status': sel.approval_status,
            'customization': 'Yes' if sel.customization else 'No',
            'profile_image': sel.profile_image.url if sel.profile_image else None,
            'banner_image': sel.banner_image.url if sel.banner_image else None,
        },
        'statistics': {
            'total_products': total_products,
            'active_products': active_products,
            'total_orders': total_orders,
            'total_revenue': float(total_revenue),
            'avg_rating': float(avg_rating),
            'total_reviews': total_reviews,
        },
        'products': [
            {
                'name': p.product_name,
                'price': float(p.price),
                'stock': p.stock,
                'image': p.image.url if p.image else None,
                'status': p.status
            } for p in Product.objects.filter(seller=sel)[:5]
        ],
        'recent_reviews': [
            {
                'customer': f"{r.customer.firstname} {r.customer.lastname}",
                'rating': r.rating,
                'review': r.review_text[:100],
                'product': r.product.product_name,
                'date': r.created_at.strftime('%d %b %Y')
            } for r in reviews.order_by('-created_at')[:5]
        ]
    }
    
    from django.http import JsonResponse
    return JsonResponse(data)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from datetime import date
from .models import tutorial

def admin_tutorials(request):
    # Get all tutorials
    tutorials = tutorial.objects.all().order_by('-created')
    
    # Filter by status
    status_filter = request.GET.get('status')
    if status_filter and status_filter != 'all':
        tutorials = tutorials.filter(status=status_filter)
    
    # Search
    search_query = request.GET.get('search')
    if search_query:
        tutorials = tutorials.filter(title__icontains=search_query)
    
    # Pagination
    paginator = Paginator(tutorials, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    total_tutorials = tutorial.objects.count()
    active_tutorials = tutorial.objects.filter(status='Active').count()
    inactive_tutorials = tutorial.objects.filter(status='Inactive').count()
    
    context = {
        'tutorials': page_obj,
        'total_tutorials': total_tutorials,
        'active_tutorials': active_tutorials,
        'inactive_tutorials': inactive_tutorials,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'admin_tutorials.html', context)

def admin_add_tutorial(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        video = request.FILES.get('video')
        status = request.POST.get('status', 'Active')
        
        if not title or not description:
            messages.error(request, 'Title and description are required')
            return redirect('admin_add_tutorial')
        
        # Create tutorial
        tutorial_obj = tutorial.objects.create(
            title=title,
            description=description,
            video_url=video,
            status=status,
            created=date.today()
        )
        
        messages.success(request, 'Tutorial added successfully!')
        return redirect('admin_tutorials')
    
    return render(request, 'admin_add_tutorial.html')

def admin_edit_tutorial(request, tutorial_id):
    tutorial_obj = get_object_or_404(tutorial, id=tutorial_id)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        video = request.FILES.get('video')
        status = request.POST.get('status')
        
        if not title or not description:
            messages.error(request, 'Title and description are required')
            return redirect('admin_edit_tutorial', tutorial_id=tutorial_id)
        
        # Update fields
        tutorial_obj.title = title
        tutorial_obj.description = description
        if video:
            tutorial_obj.video_url = video
        tutorial_obj.status = status
        tutorial_obj.save()
        
        messages.success(request, 'Tutorial updated successfully!')
        return redirect('admin_tutorials')
    
    context = {
        'tutorial': tutorial_obj
    }
    return render(request, 'admin_edit_tutorial.html', context)

@require_POST
def admin_delete_tutorial(request, tutorial_id):
    tutorial_obj = get_object_or_404(tutorial, id=tutorial_id)
    
    try:
        # Delete video file
        if tutorial_obj.video_url:
            tutorial_obj.video_url.delete()
        
        # Delete database record
        tutorial_obj.delete()
        
        return JsonResponse({'success': True, 'message': 'Tutorial deleted successfully'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@require_POST
def admin_toggle_tutorial_status(request, tutorial_id):
    tutorial_obj = get_object_or_404(tutorial, id=tutorial_id)
    
    try:
        tutorial_obj.status = 'Inactive' if tutorial_obj.status == 'Active' else 'Active'
        tutorial_obj.save()
        
        return JsonResponse({
            'success': True,
            'new_status': tutorial_obj.status,
            'message': f'Tutorial status changed to {tutorial_obj.status}'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

from django.shortcuts import render
from django.db.models import Count, Sum, Avg, Q
from django.db.models.functions import TruncMonth, TruncDay
from datetime import datetime, timedelta
from homeapp.models import seller, customer, login
from sellerapp.models import Product
from userapp.models import tbl_ordermaster, tbl_order, TblPayment, tbl_review, tbl_customrequest
from adminapp.models import tutorial
from django.utils import timezone
from collections import defaultdict
import json
from django.core.serializers.json import DjangoJSONEncoder

def admin_analysis(request):
    # Get date range filters from request
    days = int(request.GET.get('days', 30))
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days)
    
    # Basic Statistics
    total_sellers = seller.objects.count()
    pending_sellers = seller.objects.filter(approval_status='inactive').count()
    approved_sellers = seller.objects.filter(approval_status='active').count()
    
    total_customers = customer.objects.count()
    total_products = Product.objects.count()
    active_products = Product.objects.filter(status='ACTIVE').count()
    
    # Order Statistics
    total_orders = tbl_ordermaster.objects.filter(
        created_at__range=[start_date, end_date]
    ).count()
    
    total_revenue = tbl_ordermaster.objects.filter(
        created_at__range=[start_date, end_date]
    ).aggregate(Sum('totalamount'))['totalamount__sum'] or 0
    
    # Order status breakdown
    order_status_counts = tbl_order.objects.filter(
        ordermaster__created_at__range=[start_date, end_date]
    ).values('status').annotate(count=Count('id'))
    
    # Payment Statistics
    payment_stats = TblPayment.objects.filter(
        payment_date__range=[start_date, end_date]
    ).values('payment_status').annotate(count=Count('id'))
    
    payment_methods = TblPayment.objects.filter(
        payment_date__range=[start_date, end_date]
    ).values('payment_method').annotate(count=Count('id'))
    
    # Revenue by month (for chart)
    monthly_revenue = tbl_ordermaster.objects.filter(
        created_at__range=[start_date, end_date]
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        total=Sum('totalamount')
    ).order_by('month')
    
    # Top selling products
    top_products = tbl_order.objects.filter(
        ordermaster__created_at__range=[start_date, end_date]
    ).values(
        'product__product_name',
        'product__seller__shop_name'
    ).annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum('itemprice')
    ).order_by('-total_quantity')[:10]
    
    # Top sellers by revenue
    top_sellers = tbl_order.objects.filter(
        ordermaster__created_at__range=[start_date, end_date]
    ).values(
        'product__seller__shop_name'
    ).annotate(
        total_revenue=Sum('itemprice'),
        total_orders=Count('id', distinct=True)
    ).order_by('-total_revenue')[:10]
    
    # Category performance
    category_performance = Product.objects.filter(
        subcategory__category__isnull=False
    ).values(
        'subcategory__category__category_name'
    ).annotate(
        product_count=Count('id'),
        total_stock=Sum('stock')
    ).order_by('-product_count')
    
    # Reviews statistics
    review_stats = {
        'total': tbl_review.objects.filter(
            created_at__date__range=[start_date, end_date]
        ).count(),
        'approved': tbl_review.objects.filter(
            
            created_at__date__range=[start_date, end_date]
        ).count(),
        'pending': tbl_review.objects.filter(
            is_approved=False,
            created_at__date__range=[start_date, end_date]
        ).count(),
        'avg_rating': tbl_review.objects.filter(
            
            created_at__date__range=[start_date, end_date]
        ).aggregate(Avg('rating'))['rating__avg'] or 0
    }
    
    # Rating distribution
    rating_distribution = tbl_review.objects.filter(
       
        created_at__date__range=[start_date, end_date]
    ).values('rating').annotate(count=Count('id')).order_by('rating')
    
    # Custom requests statistics
    custom_requests_stats = {
        'total': tbl_customrequest.objects.filter(
            created_at__date__range=[start_date, end_date]
        ).count(),
        'requested': tbl_customrequest.objects.filter(
            status='requested',
            created_at__date__range=[start_date, end_date]
        ).count(),
        'accepted': tbl_customrequest.objects.filter(
            status='accepted',
            created_at__date__range=[start_date, end_date]
        ).count(),
        'completed': tbl_customrequest.objects.filter(
            status='completed',
            created_at__date__range=[start_date, end_date]
        ).count(),
        'total_revenue': tbl_customrequest.objects.filter(
            paymentstatus='completed',
            created_at__date__range=[start_date, end_date]
        ).aggregate(Sum('amount'))['amount__sum'] or 0
    }
    
    # Tutorials statistics
    tutorial_stats = {
        'total': tutorial.objects.count(),
        'active': tutorial.objects.filter(status='Active').count()
    }
    
    # Daily orders for the last 30 days
    daily_orders = tbl_ordermaster.objects.filter(
        created_at__range=[start_date, end_date]
    ).annotate(
        day=TruncDay('created_at')
    ).values('day').annotate(
        order_count=Count('id'),
        revenue=Sum('totalamount')
    ).order_by('day')
    
    # Prepare data for charts with proper serialization
    
    # For monthly revenue - handle None values
    monthly_labels = []
    monthly_data = []
    for item in monthly_revenue:
        if item['month']:
            monthly_labels.append(item['month'].strftime('%B %Y'))
        else:
            monthly_labels.append('N/A')
        monthly_data.append(float(item['total']) if item['total'] else 0)
    
    # For daily orders
    daily_labels = []
    daily_orders_count = []
    daily_revenue_values = []
    for item in daily_orders:
        if item['day']:
            daily_labels.append(item['day'].strftime('%d %b'))
        else:
            daily_labels.append('N/A')
        daily_orders_count.append(item['order_count'] or 0)
        daily_revenue_values.append(float(item['revenue'] or 0))
    
    # For rating distribution - ensure all 5 ratings are present
    rating_counts = {1:0, 2:0, 3:0, 4:0, 5:0}
    for item in rating_distribution:
        rating_counts[item['rating']] = item['count']
    
    # For order status
    order_status_labels = []
    order_status_counts = []
    for item in order_status_counts:
        order_status_labels.append(item['status'].title())
        order_status_counts.append(item['count'])
    
    # For payment methods
    payment_method_labels = []
    payment_method_counts = []
    for item in payment_methods:
        payment_method_labels.append(item['payment_method'].title() if item['payment_method'] else 'Unknown')
        payment_method_counts.append(item['count'])
    
    context = {
        'date_range': {
            'start': start_date.strftime('%Y-%m-%d'),
            'end': end_date.strftime('%Y-%m-%d'),
            'days': days
        },
        'total_sellers': total_sellers,
        'pending_sellers': pending_sellers,
        'approved_sellers': approved_sellers,
        'total_customers': total_customers,
        'total_products': total_products,
        'active_products': active_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'order_status_counts': order_status_counts,
        'payment_stats': payment_stats,
        'payment_methods': payment_methods,
        'monthly_revenue': monthly_revenue,
        'top_products': top_products,
        'top_sellers': top_sellers,
        'category_performance': category_performance,
        'review_stats': review_stats,
        'rating_distribution': rating_distribution,
        'custom_requests_stats': custom_requests_stats,
        'tutorial_stats': tutorial_stats,
        'daily_orders': daily_orders,
        
        # JSON data for charts - use safe JSON serialization
        'monthly_revenue_labels': json.dumps(monthly_labels),
        'monthly_revenue_data': json.dumps(monthly_data),
        'daily_orders_labels': json.dumps(daily_labels),
        'daily_orders_data': json.dumps(daily_orders_count),
        'daily_revenue_data': json.dumps(daily_revenue_values),
        'rating_labels': json.dumps(['1 Star', '2 Stars', '3 Stars', '4 Stars', '5 Stars']),
        'rating_data': json.dumps([rating_counts[i] for i in range(1, 6)]),
        'order_status_labels': json.dumps(order_status_labels),
        'order_status_data': json.dumps(order_status_counts),
        'payment_method_labels': json.dumps(payment_method_labels),
        'payment_method_data': json.dumps(payment_method_counts),
    }
    
    return render(request, 'admin_analysis.html', context)


from homeapp.models import feedback

def admin_feedback(request):
    feedbacks = feedback.objects.all().order_by('-submitted_at')
    return render(request, 'admin_feedback.html', {'feedbacks': feedbacks})

def delete_feedback(request, id):
    feedback_obj = get_object_or_404(feedback, id=id)
    feedback_obj.delete()
    messages.success(request, 'Feedback deleted successfully')
    return redirect('admin_feedback')

def mark_feedback_read(request, id):
    feedback_obj = get_object_or_404(feedback, id=id)
    feedback_obj.is_read = True
    feedback_obj.save()
    return redirect('admin_feedback')

def mark_feedback_unread(request, id):
    feedback_obj = get_object_or_404(feedback, id=id)
    feedback_obj.is_read = False
    feedback_obj.save()
    return redirect('admin_feedback')
