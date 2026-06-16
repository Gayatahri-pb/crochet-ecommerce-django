from django.contrib import admin
from django.urls import path
from .import views

urlpatterns = [
    path('',views.loadindex,name='index'),
    path('index/',views.loadindex,name='index'),
     path('seller-register/', views.seller_register, name='seller_register'),
     path('customer_register/', views.customer_register, name='customer_register'),
     path('login/', views.user_login, name='login'),
     path('logout/', views.logout_view, name='logout'),
     path('submit-feedback/', views.submit_feedback, name='submit_feedback'),
]
