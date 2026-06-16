from django import forms
from django.core.exceptions import ValidationError
from .models import *
import re
from django.utils import timezone




class SellerRegistrationForm(forms.ModelForm):
    # Add email and password fields for login
    email = forms.EmailField(
        max_length=100,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter email address',
            'required': 'required'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password',
            'required': 'required'
        })
    )
    
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password',
            'required': 'required'
        })
    )
    
    class Meta:
        model = seller
        fields = '__all__'
        exclude = ['login_id', 'joined_at', 'approval_status']
        labels = {
            'shop_name': 'Shop Name',
            'bio': 'Shop Description',
            'phone': 'Phone Number',
            'profile_image': 'Profile Image',
            'banner_image': 'Shop Banner Image',
            'customization': 'Allow Custom Orders'
        }
        
        widgets = {
            'shop_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your shop name',
                'required': 'required'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your shop and products...',
                'rows': 4,
                'required': 'required'
            }),
            'phone': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter 10-digit phone number',
                'required': 'required'
            }),
            'profile_image': forms.FileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
            'banner_image': forms.FileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
            'customization': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
    
    def clean_email(self):
        """Validate email uniqueness"""
        email = self.cleaned_data.get('email')
        if login.objects.filter(email=email).exists():
            raise forms.ValidationError("This email address is already registered.")
        return email
    
    def clean_password(self):
        """Validate password strength"""
        password = self.cleaned_data.get('password')
        if len(password) < 6:
            raise forms.ValidationError("Password must be at least 6 characters long.")
        
        # Check for at least one uppercase letter
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError("Password must contain at least one uppercase letter.")
        
        # Check for at least one digit
        if not re.search(r'\d', password):
            raise forms.ValidationError("Password must contain at least one digit.")
        
        return password
    
    def clean(self):
        """Validate password match"""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        
        return cleaned_data
    
    def clean_shop_name(self):
        """Validate shop name"""
        shop_name = self.cleaned_data.get('shop_name')
        if not shop_name:
            raise forms.ValidationError("Shop name is required.")
        if len(shop_name) < 3:
            raise forms.ValidationError("Shop name must be at least 3 characters long.")
        return shop_name
    
    def clean_bio(self):
        """Validate shop description"""
        bio = self.cleaned_data.get('bio')
        if not bio:
            raise forms.ValidationError("Shop description is required.")
        if len(bio) < 20:
            raise forms.ValidationError("Please provide a detailed description (at least 20 characters).")
        return bio
    
    def clean_phone(self):
        """Validate phone number"""
        phone = self.cleaned_data.get('phone')
        if not phone:
            raise forms.ValidationError("Phone number is required.")
        
        # Convert to string for validation
        phone_str = str(phone)
        
        # Check length
        if len(phone_str) != 10:
            raise forms.ValidationError("Phone number must be exactly 10 digits long.")
        
        # Check if it's a valid Indian mobile number
        if phone_str[0] not in ['6', '7', '8', '9']:
            raise forms.ValidationError("Please enter a valid mobile number.")
        
        return phone
    


class CustomerRegistrationForm(forms.ModelForm):
    # Add email and password fields for login
    email = forms.EmailField(
        max_length=100,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter email address',
            'required': 'required'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password',
            'required': 'required'
        })
    )
    
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password',
            'required': 'required'
        })
    )
    
    class Meta:
        model = customer
        fields = '__all__'
        exclude = ['login_id', 'created_at']
        labels = {
            'firstname': 'First Name',
            'lastname': 'Last Name',
            'phone': 'Phone Number',
            'profile_image': 'Profile Image',
        }
        
        widgets = {
            'firstname': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your first name',
                'required': 'required'
            }),
            'lastname': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your last name',
                'required': 'required'
            }),
            'phone': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter 10-digit phone number',
                'required': 'required'
            }),
            'profile_image': forms.FileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
        }
    
    def clean_email(self):
        """Validate email uniqueness"""
        email = self.cleaned_data.get('email')
        if login.objects.filter(email=email).exists():
            raise forms.ValidationError("This email address is already registered.")
        return email
    
    def clean_password(self):
        """Validate password strength"""
        password = self.cleaned_data.get('password')
        if len(password) < 6:
            raise forms.ValidationError("Password must be at least 6 characters long.")
        
        # Check for at least one uppercase letter
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError("Password must contain at least one uppercase letter.")
        
        # Check for at least one digit
        if not re.search(r'\d', password):
            raise forms.ValidationError("Password must contain at least one digit.")
        
        return password
    
    def clean(self):
        """Validate password match"""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        
        return cleaned_data
    
    def clean_firstname(self):
        """Validate first name"""
        firstname = self.cleaned_data.get('firstname')
        if not firstname:
            raise forms.ValidationError("First name is required.")
        if len(firstname) < 2:
            raise forms.ValidationError("First name must be at least 2 characters long.")
        if not firstname.replace(" ", "").isalpha():
            raise forms.ValidationError("First name should contain only letters.")
        return firstname
    
    def clean_lastname(self):
        """Validate last name"""
        lastname = self.cleaned_data.get('lastname')
        if not lastname:
            raise forms.ValidationError("Last name is required.")
        if len(lastname) < 2:
            raise forms.ValidationError("Last name must be at least 2 characters long.")
        if not lastname.replace(" ", "").isalpha():
            raise forms.ValidationError("Last name should contain only letters.")
        return lastname
    
    def clean_phone(self):
        """Validate phone number"""
        phone = self.cleaned_data.get('phone')
        if not phone:
            raise forms.ValidationError("Phone number is required.")
        
        # Convert to string for validation
        phone_str = str(phone)
        
        # Check length
        if len(phone_str) != 10:
            raise forms.ValidationError("Phone number must be exactly 10 digits long.")
        
        # Check if it's a valid Indian mobile number
        if phone_str[0] not in ['6', '7', '8', '9']:
            raise forms.ValidationError("Please enter a valid mobile number.")
        
        return phone
class LoginForms(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = login
        fields = ['email', 'password']
        labels = {
            'email': 'Enter your email',
            'password': 'Enter your password'
        }
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'}),
        }