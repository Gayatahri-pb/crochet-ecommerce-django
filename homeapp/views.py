from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import *
from .models import *
from django.utils import timezone
from adminapp.models import *


# Create your views here.

def loadindex(request):
    # Get the 3 most recent active tutorials
    recent_tutorials = tutorial.objects.filter(status='Active').order_by('-created')[:3]
    
    return render(request, 'index.html', {
        'tutorials': recent_tutorials
    })


def seller_register(request):
    if request.method == "POST":
        form = SellerRegistrationForm(request.POST, request.FILES)
        
        if form.is_valid():
            # Extract data from form
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            shop_name = form.cleaned_data['shop_name']
            bio = form.cleaned_data['bio']
            phone = form.cleaned_data['phone']
            profile_image = form.cleaned_data.get('profile_image')
            banner_image = form.cleaned_data.get('banner_image')
            customization = form.cleaned_data.get('customization', True)
            
            print(f"Seller Registration: {shop_name}")
            print(f"Email: {email}")
            print(f"Phone: {phone}")
            
            try:
                # Create login record first
                keyuser = "seller"
                logindata = login(email=email, password=password, keyuser=keyuser)
                logindata.save()
                print("Login data saved")
                
                # Create seller record
                seller_data = seller(
                    login_id=logindata,
                    shop_name=shop_name,
                    bio=bio,
                    phone=phone,
                    customization=customization,
                    approval_status='pending',
                    joined_at=timezone.now()
                )
                
                # Handle profile image if provided
                if profile_image:
                    seller_data.profile_image = profile_image
                
                # Handle banner image if provided
                if banner_image:
                    seller_data.banner_image = banner_image
                
                seller_data.save()
                print("Seller registration saved successfully!")
                
                # Show success message
                messages.success(request, "Seller registration submitted successfully! Your account will be activated after admin approval.")
                
                # Redirect to home or login page
                return redirect('home')  # Change 'home' to your actual home URL name
                
            except Exception as e:
                print(f"Error saving data: {e}")
                messages.error(request, f"Registration failed: {str(e)}")
                return render(request, 'seller_registration.html', {'form': form})
                
        else:
            print("Form validation failed")
            print(form.errors)
            messages.error(request, "Please correct the errors below.")
            return render(request, 'seller_registration.html', {'form': form})
    
    else:
        # GET request - show empty form
        form = SellerRegistrationForm()
        return render(request, 'seller_registration.html', {'form': form})
    


def customer_register(request):
    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST, request.FILES)
        
        if form.is_valid():
            # Extract data from form
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            firstname = form.cleaned_data['firstname']
            lastname = form.cleaned_data['lastname']
            phone = form.cleaned_data['phone']
            profile_image = form.cleaned_data.get('profile_image')
            
            print(f"Customer Registration: {firstname} {lastname}")
            print(f"Email: {email}")
            print(f"Phone: {phone}")
            
            try:
                # Create login record first
                keyuser = "customer"
                logindata = login(email=email, password=password, keyuser=keyuser)
                logindata.save()
                print("Login data saved")
                
                # Create customer record
                customer_data = customer(
                    login_id=logindata,
                    firstname=firstname,
                    lastname=lastname,
                    phone=phone,
                    created_at=timezone.now()
                )
                
                # Handle profile image if provided
                if profile_image:
                    customer_data.profile_image = profile_image
                
                customer_data.save()
                print("Customer registration saved successfully!")
                
                # Show success message
                messages.success(request, "Registration successful! You can now login to your account.")
                
                # Redirect to login page
                return redirect('login')  # Change 'login' to your actual login URL name
                
            except Exception as e:
                print(f"Error saving data: {e}")
                messages.error(request, f"Registration failed: {str(e)}")
                return render(request, 'customer_registration.html', {'form': form})
                
        else:
            print("Form validation failed")
            print(form.errors)
            messages.error(request, "Please correct the errors below.")
            return render(request, 'customer_registration.html', {'form': form})
    
    else:
        # GET request - show empty form
        form = CustomerRegistrationForm()
        return render(request, 'customer_registration.html', {'form': form})

def user_login(request):
    if request.method == "POST":
        form = LoginForms(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            
            # Check if user exists with email and password
            if login.objects.filter(email=email, password=password).exists():
                print("Login successful")
                userdetail = login.objects.get(email=email, password=password)
                
                # Store user info in session
                request.session['loginid'] = userdetail.id
                request.session['email'] = userdetail.email
                request.session['keyuser'] = userdetail.keyuser
                 
                # Redirect based on keyuser from database
                if userdetail.keyuser == 'admin':
                    return redirect('admin_analysis')
                      # You need to create this view
                elif userdetail.keyuser == 'seller':
                    sellerdata=seller.objects.get(login_id=userdetail.id)
                    request.session['sellerid']=sellerdata.id
                    return redirect('sellerhome')
                elif userdetail.keyuser == 'customer':
                    customerdata=customer.objects.get(login_id=userdetail.id)
                    request.session['customerid']=customerdata.id
                    return redirect('userhome')  # You need to create this view
                else:
                    messages.error(request, "Invalid user type.")
                    return render(request, 'login.html', {'form': form})
            else:
                messages.error(request, "Invalid email or password")
                return render(request, 'login.html', {'form': form})
        else:
            # Form validation failed
            messages.error(request, "Please correct the errors below.")
            return render(request, 'login.html', {'form': form})
    
    else:
        # GET request - show empty form
        form = LoginForms()
        return render(request, 'login.html', {'form': form})
    

from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib import messages

def logout_view(request):
    # Clear the session
    request.session.flush()
    # Show logout message
    messages.success(request, 'You have been successfully logged out.')
    # Redirect to login page
    return redirect('index')  # Change this to your login URL name

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import feedback
from django.core.mail import send_mail
from django.conf import settings

def submit_feedback(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        title = request.POST.get('title')
        message = request.POST.get('message')
        
        # Save feedback to database
        feedback_obj = feedback.objects.create(
            name=name,
            email=email,
            title=title,
            message=message
        )
        
        # Optional: Send email notification to admin
        try:
            send_mail(
                f'New Feedback: {title}',
                f'From: {name}\nEmail: {email}\n\nMessage: {message}',
                settings.DEFAULT_FROM_EMAIL,
                ['admin@cozyloops.com'],
                fail_silently=True,
            )
        except:
            pass  # Email sending failed, but feedback is saved
        
        messages.success(request, 'Thank you for your feedback! We appreciate your input.')
        return redirect('index')  # Redirect back to home page
    
    return redirect('index')
