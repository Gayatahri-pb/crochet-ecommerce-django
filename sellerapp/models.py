from django.db import models
from homeapp.models import*
from adminapp.models import*

# Create your models here.
class Product(models.Model):
    seller = models.ForeignKey('homeapp.seller', on_delete=models.CASCADE)
    product_name = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()
    image = models.FileField(upload_to='product_pic/',blank=True)
    subcategory=models.ForeignKey('adminapp.SubCategory', on_delete=models.CASCADE)
    status = models.CharField(
        max_length=20,
        choices=[
            ('ACTIVE', 'Active'),
            ('INACTIVE', 'Inactive')
        ],
        default='ACTIVE'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.product_name
    

class tbl_customproductimages(models.Model):
    seller = models.ForeignKey('homeapp.seller', on_delete=models.CASCADE)
    images_path = models.FileField(upload_to='custom_product_pics/', blank=True)
    description = models.TextField()
   
    
    def __str__(self):
        return f"Custom Product by {self.seller.shop_name} - {self.id}"
    
class tbl_customimages(models.Model):
    seller = models.ForeignKey('homeapp.seller', on_delete=models.CASCADE)
    images_path = models.FileField(upload_to='custom_product_pics/', blank=True)
    description = models.TextField()
   

    