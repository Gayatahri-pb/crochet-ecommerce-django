from django.db import models
from homeapp.models import*

# Create your models here.

class Cart(models.Model):
    customer = models.ForeignKey(customer, on_delete=models.CASCADE)
    product = models.ForeignKey('sellerapp.Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'product')  # Prevents duplicate cart items for same product

    def __str__(self):
        return f"{self.customer.firstname}'s cart - {self.product.product_name}"
    

from datetime import date
class tbl_deliveryaddress(models.Model):
    customer = models.ForeignKey(customer, on_delete=models.CASCADE)
    house_name_number = models.CharField(max_length=255, verbose_name="House Name/Number")
    place = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    pin = models.CharField(max_length=10)  # Using CharField to handle leading zeros
    contact_number = models.CharField(max_length=15)
    is_default = models.BooleanField(default=False, verbose_name="Set as Default Address")
    created_at = models.DateField(default=date.today)

class tbl_ordermaster(models.Model):
    customer = models.ForeignKey(customer, on_delete=models.CASCADE)
    deliveryaddress=models.ForeignKey(tbl_deliveryaddress,on_delete=models.CASCADE)
    created_at = models.DateField(default=date.today)
    totalamount=models.DecimalField(max_digits=10, decimal_places=2)
    
from sellerapp.models import*
class tbl_order(models.Model):
    ordermaster=models.ForeignKey(tbl_ordermaster, on_delete=models.CASCADE)
    product=models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity=models.IntegerField()
    itemprice=models.DecimalField(max_digits=10, decimal_places=2)
    status=models.CharField(default="pending",max_length=100)

class TblPayment(models.Model):
    ordermaster = models.ForeignKey(tbl_ordermaster,on_delete=models.CASCADE)
    payment_method = models.CharField(max_length=20)
    payment_date = models.DateField(default=date.today)
    payment_status = models.CharField(max_length=20,default='pending')

class tbl_review(models.Model):
    customer = models.ForeignKey(customer, on_delete=models.CASCADE)
    product = models.ForeignKey('sellerapp.product', on_delete=models.CASCADE)
    order_item = models.ForeignKey(tbl_order, on_delete=models.CASCADE, null=True, blank=True)  # Link to specific order item
    rating = models.IntegerField(choices=[(1, '1 Star'), (2, '2 Stars'), (3, '3 Stars'), (4, '4 Stars'), (5, '5 Stars')])
    review_text = models.TextField()
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_approved = models.BooleanField(default=False)  # For admin approval
    
    class Meta:
        unique_together = ['customer', 'product', 'order_item']  # Prevent multiple reviews for same product in same order
    
    def __str__(self):
        return f"Review by {self.customer.f_name} for {self.product.product_name}"


class tbl_customrequest(models.Model):
    customer = models.ForeignKey(customer, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    details = models.TextField()
    sellerid = models.ForeignKey('homeapp.seller', on_delete=models.CASCADE)
    status = models.CharField(max_length=100, default="requested")
    photo = models.FileField(upload_to='custom_requests/', blank=True)
    deliveryaddress = models.ForeignKey(tbl_deliveryaddress, on_delete=models.SET_NULL, null=True, blank=True)
    deliverydate_at = models.DateField(blank=True,null=True)
    paymentstatus=models.CharField(max_length=100,default="pending")
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    def __str__(self):
        return f"Request from {self.customer.firstname} to {self.sellerid.shop_name}"
    

class Wishlist(models.Model):
    customer = models.ForeignKey(customer, on_delete=models.CASCADE)
    product = models.ForeignKey('sellerapp.Product', on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'product')  # Prevent duplicate wishlist items

    def __str__(self):
        return f"{self.customer.firstname}'s wishlist - {self.product.product_name}"