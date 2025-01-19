from django.contrib import admin
from product_app.models import Category, Subcategory, Banner, Product, ProductImage, ProductSpecification, ProductType, ProductFeature

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

class ProductFeatureInline(admin.TabularInline):
    model = ProductFeature
    extra = 1

class ProductSpecificationInline(admin.TabularInline):
    model = ProductSpecification
    extra = 1

class ProductTypeInline(admin.TabularInline):
    model = ProductType
    extra = 1

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'public_id', 'created_at', 'updated_at')
    search_fields = ('name', 'public_id')
    list_filter = ('created_at', 'updated_at')

@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'public_id', 'category', 'created_at', 'updated_at')
    search_fields = ('name', 'public_id')
    list_filter = ('category', 'created_at', 'updated_at')

@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('position', 'created_at', 'updated_at')
    search_fields = ('position',)
    list_filter = ('created_at', 'updated_at')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'public_id', 'subcategory', 'created_at', 'updated_at')
    search_fields = ('name', 'public_id', 'subcategory__name')
    list_filter = ('subcategory', 'created_at', 'updated_at')
    inlines = [ProductImageInline, ProductSpecificationInline, ProductTypeInline, ProductFeatureInline]

