from django.db import models




class Register(models.Model):

    name=models.CharField(max_length=200)
    
    password=models.CharField(max_length=200)

    phonenumber=models.IntegerField() 

    email=models.CharField(max_length=200)

    def str(self):
        
        return self.name
    


class Login(models.Model):
    name = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=150)

    def _str_(self):
        return self.name
    




class MenuItem(models.Model):
    CATEGORY_CHOICES = (
        ('Breakfast', 'Breakfast'),
        ('Lunch', 'Lunch'),
        ('Dinner', 'Dinner'),
    )

    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=7, decimal_places=2)
    ingredients = models.CharField(max_length=255)
    image = models.ImageField(upload_to='menu_images/')

    def __str__(self):
        return self.name
    





class Order(models.Model):
    PAYMENT_CHOICES = [
        ('UPI', 'UPI'),
        ('CARD', 'Card'),
        ('COD', 'Cash on Delivery')
    ]

    user = models.ForeignKey('Register', on_delete=models.CASCADE)  # keep Register
    item_name = models.CharField(max_length=100)
    item_price = models.FloatField()
    quantity = models.IntegerField()
    total_amount = models.FloatField()
    image_url = models.CharField(max_length=255)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES)
    ordered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item_name} - {self.user.name}"
    

