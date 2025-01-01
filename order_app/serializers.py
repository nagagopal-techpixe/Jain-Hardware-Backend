from collections import OrderedDict
from rest_framework import serializers
from .models import Cart, CartItem, OrderAddress, OrderProduct, Orders
from product_app.serializers import ProductSerializer, ProductTypeSerializer

class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.SerializerMethodField()
    discount = serializers.SerializerMethodField()
    product_type = ProductTypeSerializer(read_only=True)  # To include product type details
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'cart', 'quantity', 'product', 'product_type', 'currency', 'discount', 'total_price']
        read_only_fields = ['cart','id']
    
    def get_product(self, obj):
        product = obj.product_type.product
        data = ProductSerializer(product).data
        return data
    
    def get_discount(self, obj):
        discount = obj.product_type.product.discount_premium if obj.cart.user.user_type in ('PU', 'SU') else obj.product_type.product.discount_regular
        return discount
    
    def get_total_price(self, obj): 
        total_price = obj.get_effective_price()
        return total_price  

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, required=False)

    class Meta:
        model = Cart
        fields = ['id', 'user', 'currency', 'items']
        read_only_fields = ['user', 'id']
        
    def to_representation(self, instance):
        payload = super().to_representation(instance)
        items = payload.pop("items")
        item_dict = OrderedDict()
        for item in items:
            if item.get("id"):
                item_dict[item.get("id")] = item
            
        payload["items"] = item_dict
        return payload

class OrderAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderAddress
        fields = [
            'id', 'name', 'email', 'phone', 
            'address', 'city', 'state', 'country', 'zip_code'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class OrderProductSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)  # To include product details
    product_type = ProductTypeSerializer(read_only=True)  # To include product type details
    
    class Meta:
        model = OrderProduct
        fields = [
            'id', 'product', 'product_type', 'quantity', 
            'single_price', 'currency', 'discount'
        ]
        read_only_fields = ['created_at', 'updated_at']


class OrdersSerializer(serializers.ModelSerializer):
    address = OrderAddressSerializer()  # Nested serializer for address
    products = OrderProductSerializer(many=True, read_only=True)  # Related products

    class Meta:
        model = Orders
        fields = [
            'id', 'order_id', 'total_price', 'currency', 
            'user', 'address', 'payment_mode', 'status', 
            'products', 'tracking_id', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']