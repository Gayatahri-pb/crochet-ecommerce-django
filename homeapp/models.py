from django.db import models

class login(models.Model):
    email=models.EmailField(max_length=100)
    password=models.CharField(max_length=100)
    keyuser=models.CharField(max_length=20)
class seller(models.Model):
    login_id=models.ForeignKey(login,on_delete=models.CASCADE)
    shop_name=models.CharField(max_length=150)
    bio = models.TextField()
    phone = models.BigIntegerField()
    profile_image=models.FileField(upload_to='profile_pic/',blank=True)
    banner_image=models.FileField(upload_to='banner_pic/',blank=True)
    approval_status=models.CharField(max_length=50,default='inactive')
    customization=models.BooleanField(default=True)
    joined_at=models.DateTimeField()
class customer(models.Model):
    login_id=models.ForeignKey(login,on_delete=models.CASCADE)
    firstname = models.CharField(max_length=100)
    lastname = models.CharField(max_length=100)
    phone = models.BigIntegerField()
    profile_image=models.FileField(upload_to='profile_pic/',blank=True)
    created_at=models.DateTimeField()



class feedback(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    title = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.name} - {self.title}"
    
    class Meta:
        ordering = ['-submitted_at']
