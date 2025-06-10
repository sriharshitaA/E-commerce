from django.db import models
from eclora_app.models import Product
from django.contrib.auth.models import User
from eclora_app.models import Coupon


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_METHODS = [
        ('cod', 'Cash on Delivery'),
        ('card', 'Credit/Debit Card'),
        ('paypal', 'PayPal'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    created_at = models.DateTimeField(auto_now_add=True)
    coupon = models.ForeignKey(Coupon, null=True, blank=True, on_delete=models.SET_NULL)
    #discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    '''def get_total_cost_before_discount(self):
        return sum(item.get_total_price() for item in self.items.all())
    
    def get_total_cost(self):
        return self.get_total_cost_before_discount() - self.discount'''
    
    def get_subtotal(self):
        return sum(item.get_total_price() for item in self.items.all())

    def get_discount(self):
        if self.coupon and self.coupon.is_valid():
            return (self.get_subtotal() * self.coupon.discount) / 100
        return 0

    def get_total(self):
        return self.get_subtotal() - self.get_discount()

    
    def __str__(self):
        return f"Order #{self.id} - {self.name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.Name}"
    def get_total_price(self):
        return self.price * self.quantity




