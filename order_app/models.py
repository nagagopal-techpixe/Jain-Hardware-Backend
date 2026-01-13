from django.db import models
from product_app.models import Product, ProductType
from auth_app.models import User, Address
# Create your models here.

status_choices = (
    ('Ordered', 'Ordered'),
    ('Shipped', 'Shipped'),
    ('On The Way', 'On The Way'),
    ('Delivered', 'Delivered'),
    ('Cancelled', 'Cancelled')
)

payment_mode = (
    ('COD', 'Cash On Delivery'),
    # ('OP', 'Online Payment')
)

class AbstractTime(models.Model):
    """ For Every Database Table """
    created_at = models.DateTimeField("Created Date", auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class OrderProduct(AbstractTime):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_type = models.ForeignKey(ProductType, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    single_price = models.FloatField(null=False, blank=False)
    currency = models.CharField(max_length=3, choices=[('KD', 'KD')])
    discount = models.FloatField(null=False, blank=False, default=0.0)  
    order = models.ForeignKey('Orders', on_delete=models.CASCADE, related_name='products') 


    def __str__(self):
        return f"{self.quantity} of {self.product.name}"

class OrderAddress(AbstractTime):
    name = models.CharField(max_length=255)
    email = models.CharField(max_length=255, default='')
    phone = models.CharField(max_length=255, default='')
    address = models.CharField(max_length=255, null=False, blank=False)
    city = models.CharField(max_length=255, null=False, blank=False)
    state = models.CharField(max_length=255, null=False, blank=False)
    country = models.CharField(max_length=255, null=False, blank=False)
    zip_code = models.CharField(max_length=255, null=False, blank=False)


class Orders(AbstractTime):
    order_id = models.TextField(null=False, blank=False)
    total_price = models.FloatField(null=False, blank=False)
    currency = models.CharField(max_length=3, choices=[('KD', 'KD')])
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    address = models.ForeignKey(OrderAddress, on_delete=models.SET_NULL, null=True, blank=True)
    payment_mode = models.CharField(max_length=255, choices=payment_mode, default='COD')
    tracking_id = models.TextField(null=True, blank=True)
    status = models.CharField(choices=status_choices,
                              max_length=30, default='Ordered')

    def __str__(self):
        return self.user.email if self.user else "Guest User"

class Cart(AbstractTime):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    currency = models.CharField(max_length=3, choices=[('KD', 'KD')], default='KD')

    def __str__(self):
        return f"Cart of {self.user.email}"

class CartItem(AbstractTime):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="cart_items")
    quantity = models.PositiveIntegerField(default=1)
    product_type = models.ForeignKey(ProductType, on_delete=models.CASCADE)
    currency = models.CharField(max_length=3, choices=[('KD', 'KD')])
    
    def __str__(self):
        return f"{self.quantity} of {self.product_type.product.name} in cart of {self.cart.user.email}"

    def get_discount(self):
        discount = self.product_type.product.discount_premium if self.cart.user.user_type in ('PU', 'SU') else self.product_type.product.discount_regular
        return discount
        
    def get_effective_price(self):
        """
        Calculate the effective price after applying percentage discount for the cart item.
        The effective price is calculated as:
        (single_price - (single_price * (discount / 100))) * quantity
        """
        # Calculate the discount amount
        single_price = self.product_type.price
        discount = self.get_discount()
        
        discount_amount = single_price * (discount / 100)
        # Calculate the price after discount
        price_after_discount = single_price - discount_amount
        # Ensure price doesn't go below zero
        effective_price = max(price_after_discount, 0) * self.quantity
        
        return effective_price
    # def save(self, *args, **kwargs):
    #     # Update total price when saving the cart item
    #     self.single_price = self.product.price
    #     super().save(*args, **kwargs)
        
    #     # Update the cart's total price
    #     self.cart.total_price = sum(item.single_price * item.quantity for item in self.cart.items.all())
    #     self.cart.save()
    
    