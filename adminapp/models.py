from django.db import models
from datetime import date

class Category(models.Model):
    STATUS_CHOICES = (
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
    )

    category_name = models.CharField(max_length=100)
    description = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')

    def __str__(self):
        return self.category_name
    
class SubCategory(models.Model):
    sub_name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    def __str__(self):
        return self.sub_name



from django.db import models
from datetime import date

class tutorial(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    video_url = models.FileField(upload_to='tutorials/', blank=True)
    status = models.CharField(max_length=200, default="Active")
    created = models.DateField(default=date.today)
    
    def __str__(self):
        return self.title 
    

