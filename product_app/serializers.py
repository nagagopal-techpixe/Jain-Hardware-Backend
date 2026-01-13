# serializers.py
from rest_framework import serializers
from django.conf import settings
from django.core.cache import cache
from product_app.models import (
    Category, Subcategory, ProductType, Product, 
    ProductSpecification, ProductImage, Banner, ProductFeature
)

class ProductTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductType
        fields = ['id', 'name', 'price', 'currency', 'unit_type', 'stock_quantity']

class ProductImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductImage
        fields = ['image', 'alt_text']
        
    def get_image(self, obj):
        if obj.image:
            return f"{settings.MEDIA_URL}{obj.image}"
        return None

class ProductFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductFeature
        fields = ['value']

class ProductSpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSpecification
        fields = ['name', 'value']

class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True)
    product_type = ProductTypeSerializer(many=True)
    discount = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'public_id', 'name',
            'discount', 'images', 'product_type'
        ]
        read_only_fields = ['public_id']
        
    def get_discount(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated and user.user_type in ('PU', 'SU'):
            return obj.discount_premium
        return obj.discount_regular

class ProductSearchSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True)
    product_type = ProductTypeSerializer(many=True)
    discount = serializers.SerializerMethodField()
    sub_category = serializers.CharField(source='subcategory.public_id')
    category = serializers.CharField(source='subcategory.category.public_id')
    
    class Meta:
        model = Product
        fields = [
            'id', 'public_id', 'name', 'sub_category',
            'discount', 'images', 'product_type', 'category'
        ]
        read_only_fields = ['public_id']
        
    def get_discount(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated and user.user_type in ('PU', 'SU'):
            return obj.discount_premium
        return obj.discount_regular

class LatestProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True)
    product_type = ProductTypeSerializer(many=True)
    discount = serializers.SerializerMethodField()
    slug = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'public_id', 'name',
            'discount', 'images', 'product_type', 'slug'
        ]
        read_only_fields = ['public_id']
        
    def get_discount(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated and user.user_type in ('PU', 'SU'):
            return obj.discount_premium
        return obj.discount_regular
    
    def get_slug(self, obj):
        return f"{obj.subcategory.category.public_id}/{obj.subcategory.public_id}/{obj.public_id}"

class ProductDetailSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True)
    specifications = ProductSpecificationSerializer(many=True)
    features = ProductFeatureSerializer(many=True)
    product_type = ProductTypeSerializer(many=True)
    discount = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'public_id', 'name', 'description', 'features',
            'discount', 'images', 'specifications', 'product_type', 'accessory'
        ]
        read_only_fields = ['public_id']
        
    def get_discount(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated and user.user_type in ('PU', 'SU'):
            return obj.discount_premium
        return obj.discount_regular

class ProductTypeDetailSerializer(serializers.ModelSerializer):
    product = ProductDetailSerializer()
    effective_price = serializers.SerializerMethodField()
    class Meta:
        model = ProductType
        fields = ['id', 'name', 'price', 'currency', 'unit_type', 'stock_quantity', 'product', 'effective_price']

    def get_discount(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated and user.user_type in ('PU', 'SU'):
            return obj.product.discount_premium
        return obj.product.discount_regular
    
    def get_effective_price(self, obj):
        """
        Calculate the effective price after applying percentage discount for the cart item.
        The effective price is calculated as:
        (single_price - (single_price * (discount / 100))) * quantity
        """
        # Calculate the discount amount
        single_price = obj.price
        discount = self.get_discount(obj)
        
        discount_amount = single_price * (discount / 100)
        # Calculate the price after discount
        price_after_discount = single_price - discount_amount
        return price_after_discount

class SubCategoryDetailSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = Subcategory
        fields = ['id', 'public_id', 'name', 'description', 'image']
        read_only_fields = ['public_id']
        
    def get_image(self, obj):
        if obj.image:
            return f"{settings.MEDIA_URL}{obj.image}"
        return None

class CategoryDetailSerializer(serializers.ModelSerializer):
    subcategories = SubCategoryDetailSerializer(many=True)
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'public_id', 'name', 'description', 'image', 'subcategories']
        read_only_fields = ['public_id']
        
    def get_image(self, obj):
        if obj.image:
            return f"{settings.MEDIA_URL}{obj.image}"
        return None

class CategorySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    public_id = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'public_id', 'name', 'image', 'description']
        read_only_fields = ['public_id']
        
    def get_image(self, obj):
        if obj.image:
            return f"{settings.MEDIA_URL}{obj.image}"
        return None
        
    def get_public_id(self, obj):
        subcategories = getattr(obj, "subcategories")
        if subcategories and subcategories.count() == 1:
            return f"{obj.public_id}/{subcategories.first().public_id}"
        return obj.public_id

class CategoryListSerializer(serializers.ModelSerializer):
    subcategories = SubCategoryDetailSerializer(many=True)
    public_id = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'public_id', 'name', 'subcategories']
        read_only_fields = ['public_id']
    
    def get_public_id(self, obj):
        # subcategories = getattr(obj, "subcategories")
        # if subcategories and subcategories.count() == 1:
        #     return f"{obj.public_id}/{subcategories.first().public_id}"
        return obj.public_id

class BannerSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = Banner
        fields = ['id', 'image']
        
    def get_image(self, obj):
        if obj.image:
            return f"{settings.MEDIA_URL}{obj.image}"
        return None
    
from rest_framework import serializers
from .models import Product

class ProductSerializer(serializers.ModelSerializer):
    subCategory = serializers.CharField(source='subcategory.name', read_only=True)
    category = serializers.CharField(source='subcategory.category.name', read_only=True)
    images = serializers.SerializerMethodField()
    product_type = serializers.SerializerMethodField()
    specifications = ProductSpecificationSerializer(many=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'public_id',
            'name',
            'description',
            'accessory',
            'discount_regular',
            'discount_premium',
            'subCategory',
            'category',
            'images',
            'product_type',
            'specifications',
            'features'
        ]

    def get_images(self, obj):
        return [
            {
                "image": self.context['request'].build_absolute_uri(img.image.url),
                "alt_text": img.alt_text
            } for img in obj.images.all()
        ]

    def get_product_type(self, obj):
        return [
            {
                "id": pt.id,
                "name": pt.name,
                "price": pt.price,
                "currency": pt.currency,
                "unit_type": pt.unit_type,
                "stock_quantity": pt.stock_quantity
            } for pt in obj.product_type.all()
        ]
