from rest_framework import serializers
from django.conf import settings
from product_app.models import Category, Subcategory, ProductType, Product, ProductSpecification, ProductImage, Banner

class ProductTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductType
        fields = ['id', 'name', 'price', 'currency', 'stock_quantity']

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['image', 'alt_text']
        
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        
        # Construct full URL for the image field
        if instance.image:
            representation['image'] = f"{settings.BACKEND_HOST_URL}{settings.MEDIA_URL}{instance.image}"
        
        return representation

class ProductSpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSpecification
        fields = ['name', 'value']

class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, required=False)
    specifications = ProductSpecificationSerializer(many=True, required=False)
    product_type = ProductTypeSerializer(many=True, read_only=True)
    discount = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'public_id', 'name', 'description',
            'discount', 'images', 'specifications', 'product_type'
        ]
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        
    def get_discount(self, obj):
        request = self.context.get('request')
        if request and (user := request.user) and user.is_authenticated:
            if user.user_type in ('PU', 'SU'):
                return obj.discount_premium

        return obj.discount_regular


class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, required=False)
    product_type = ProductTypeSerializer(many=True, read_only=True)
    discount = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'public_id', 'name',
            'discount', 'images', 'product_type'
        ]
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        
    def get_discount(self, obj):
        request = self.context.get('request')
        if request and (user := request.user) and user.is_authenticated:
            if user.user_type in ('PU', 'SU'):
                return obj.discount_premium

        return obj.discount_regular


class LatestProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, required=False)
    product_type = ProductTypeSerializer(many=True, read_only=True)
    discount = serializers.SerializerMethodField()
    slug = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'public_id', 'name',
            'discount', 'images', 'product_type', 'slug'
        ]
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        
    def get_discount(self, obj):
        request = self.context.get('request')
        if request and (user := request.user) and user.is_authenticated:
            if user.user_type in ('PU', 'SU'):
                return obj.discount_premium

        return obj.discount_regular
    
    def get_slug(self, obj):
        slug = f"{obj.subcategory.category.public_id}/{obj.subcategory.public_id}/{obj.public_id}"
        return slug

class ProductDetailSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, required=False)
    specifications = ProductSpecificationSerializer(many=True, required=False)
    product_type = ProductTypeSerializer(many=True, read_only=True)
    discount = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'public_id', 'name', 'description',
            'discount', 'images', 'specifications', 'product_type'
        ]
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        
    def get_discount(self, obj):
        request = self.context.get('request')
        if request and (user := request.user) and user.is_authenticated:
            if user.user_type in ('PU', 'SU'):
                return obj.discount_premium

        return obj.discount_regular


class SubCategoryDetailSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Subcategory
        fields = ['id', 'public_id', 'name', 'description', 'image']
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        
        # Construct full URL for the image field
        if instance.image:
            representation['image'] = f"{settings.BACKEND_HOST_URL}{settings.MEDIA_URL}{instance.image}"
        
        return representation

class CategoryDetailSerializer(serializers.ModelSerializer):
    subcategories = SubCategoryDetailSerializer(many=True, read_only=True)
    
    class Meta:
        model = Category
        fields = ['id', 'public_id', 'name', 'description', 'image', 'subcategories']
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        
        # Construct full URL for the image field
        if instance.image:

            representation['image'] = f"{settings.BACKEND_HOST_URL}{settings.MEDIA_URL}{instance.image}"
        
        return representation


class CategorySerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Category
        fields = ['id', 'public_id', 'name', 'image', 'description']
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        
        # Construct full URL for the image field
        if instance.image:
            representation['image'] = f"{settings.BACKEND_HOST_URL}{settings.MEDIA_URL}{instance.image}"
        
        return representation


class SubCategorySerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Subcategory
        fields = ['id', 'public_id', 'name']
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        
class CategoryListSerializer(serializers.ModelSerializer):
    subcategories = SubCategorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Category
        fields = ['id', 'public_id', 'name', 'subcategories']
        read_only_fields = ['public_id', 'created_at', 'updated_at']
        

class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ['id', 'image']
        read_only_fields = ['created_at', 'updated_at']
        
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        
        # Construct full URL for the image field
        if instance.image:
            representation['image'] = f"{settings.BACKEND_HOST_URL}{settings.MEDIA_URL}{instance.image}"
        
        return representation