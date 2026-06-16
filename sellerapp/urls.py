from django.contrib import admin
from django.urls import path,include
from .import views

urlpatterns = [
    path('sellerhome',views.loadsellerhome,name='sellerhome'),
  
    path('seller_products', views.seller_products, name='seller_products'),
    path('edit_product/<int:id>/', views.edit_product, name='edit_product'),
    path('delete_product/<int:id>/', views.delete_product, name='delete_product'),
    path('add_product', views.add_product, name='add_product'),
    path('load_subcategories', views.load_subcategories, name='load_subcategories'),

    path('orders/', views.seller_orders, name='seller_orders'),
    path('order-detail/<int:order_item_id>/', views.seller_order_detail, name='seller_order_detail'),
    path('update-order-status/<int:order_item_id>/', views.update_order_status, name='update_order_status'),


    path('custom-images/', views.seller_custom_images, name='seller_custom_images'),
    path('add-custom-image/', views.add_custom_image, name='add_custom_image'),
    path('delete-custom-image/<int:image_id>/', views.delete_custom_image, name='delete_custom_image'),

    path('custom-requests/', views.seller_custom_requests, name='seller_custom_requests'),
    path('custom-request-detail/<int:request_id>/', views.seller_custom_request_detail, name='seller_custom_request_detail'),
    path('accept-custom-request/<int:request_id>/', views.accept_custom_request, name='accept_custom_request'),
    path('reject-custom-request/<int:request_id>/', views.reject_custom_request, name='reject_custom_request'),
    path('update-request-status/<int:request_id>/', views.update_request_status, name='update_request_status'),
     path('profile/edit/', views.seller_profile_edit, name='seller_profile_edit'),
    
 ]
