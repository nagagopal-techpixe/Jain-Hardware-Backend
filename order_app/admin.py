from django.contrib import admin
from order_app.models import OrderProduct, Orders, Cart, CartItem
# Register your models here.

class OrderProductInline(admin.TabularInline):
    model = OrderProduct
    extra = 1  
    def has_add_permission(self, request, obj=None):
        return False  # Prevent adding new CartItems in the inline

    def has_change_permission(self, request, obj=None):
        return False  # Prevent changing existing CartItems in the inline

    def has_delete_permission(self, request, obj=None):
        return False  # Prevent deleting CartItems in the inline

    
@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'user_email', 'total_price', 'currency', 'status', 'address_details', 'created_at')
    search_fields = ('order_id', 'user__email')
    list_filter = ('status', 'currency', 'created_at')
    inlines = [OrderProductInline]  # Include OrderProduct as an inline
    ordering = ['-created_at']
    readonly_fields = ('address_details','order_id', 'created_at', 'updated_at', 'address', 'user', 'total_price',)
        
    def user_email(self, obj):
        """Display the user's email instead of the user object."""
        return obj.user.email if obj.user else 'No user'

    user_email.short_description = 'User Email'  # Set the column title in the admin interface

    def address_details(self, obj):
        """Display the address details associated with the order."""
        if obj.address:
            return f"{obj.address.name}, {obj.address.email}, {obj.address.phone}, {obj.address.address}, {obj.address.city}, {obj.address.state}, {obj.address.country}, {obj.address.zip_code}"
        return 'No address'

    address_details.short_description = 'Address Details'  # Set the column title for address

    # def get_queryset(self, request):
    #     """Optimize the queryset to include related user and address data."""
    #     return super().get_queryset(request).select_related('user', 'address')
    
class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 1  
    # readonly_fields = ('quantity', 'product', 'product_type', 'single_price', 'currency', 'discount')  # List fields to be read-only

    def has_add_permission(self, request, obj=None):
        return False  # Prevent adding new CartItems in the inline

    def has_change_permission(self, request, obj=None):
        return False  # Prevent changing existing CartItems in the inline

    def has_delete_permission(self, request, obj=None):
        return False  # Prevent deleting CartItems in the inline
    
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at')
    search_fields = ('user__email',)
    list_filter = ('created_at',)
    inlines = [CartItemInline]  
    ordering = ['-created_at']