from django.contrib import admin
from django.urls import path,include
from .import views
urlpatterns = [
    path('adminhome',views.loadadminhome ,name="adminhome"),
    path('admin_add_category', views.admin_add_category, name='admin_add_category'),
    path('admin_edit_category/<int:id>/', views.admin_edit_category, name='admin_edit_category'),
    path('admin_delete_category/<int:id>/', views.admin_delete_category, name='admin_delete_category'),
    path('admin_toggle_category_status/<int:id>/', views.admin_toggle_category_status, name='admin_toggle_category_status'),


    path('admin_add_subcategory', views.admin_add_subcategory, name='admin_add_subcategory'),
    path('admin_edit_subcategory/<int:id>/', views.admin_edit_subcategory, name='admin_edit_subcategory'),
    path('admin_delete_subcategory/<int:id>/', views.admin_delete_subcategory, name='admin_delete_subcategory'),

    path('admin_seller_approval', views.admin_seller_approval, name='admin_seller_approval'),
    path('approve_seller/<int:id>/', views.approve_seller, name='approve_seller'),
    path('reject_seller/<int:id>/', views.reject_seller, name='reject_seller'),
    
    path('tutorials/', views.admin_tutorials, name='admin_tutorials'),
    path('tutorials/add/', views.admin_add_tutorial, name='admin_add_tutorial'),
    path('tutorials/edit/<int:tutorial_id>/', views.admin_edit_tutorial, name='admin_edit_tutorial'),
    path('tutorials/delete/<int:tutorial_id>/', views.admin_delete_tutorial, name='admin_delete_tutorial'),
    path('tutorials/toggle-status/<int:tutorial_id>/', views.admin_toggle_tutorial_status, name='admin_toggle_tutorial_status'),
    path('analysis/', views.admin_analysis, name='admin_analysis'),

      path('get-seller-details/<int:id>/', views.get_seller_details, name='get_seller_details'),

      path('feedback/', views.admin_feedback, name='admin_feedback'),
path('delete-feedback/<int:id>/', views.delete_feedback, name='delete_feedback'),
path('mark-feedback-read/<int:id>/', views.mark_feedback_read, name='mark_feedback_read'),
path('mark-feedback-unread/<int:id>/', views.mark_feedback_unread, name='mark_feedback_unread'),
 ]
