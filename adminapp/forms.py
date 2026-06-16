from django import forms
from .models import Category

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['category_name', 'description']
        widgets = {
            'category_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter category name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter category description'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }


from .models import SubCategory

class SubCategoryForm(forms.ModelForm):
    class Meta:
        model = SubCategory
        fields = ['category', 'sub_name']
        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'sub_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter subcategory name'
            }),
        }
