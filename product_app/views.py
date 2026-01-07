
# views.py
from rest_framework.views import APIView
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework import status
from django.db.models import Sum, Prefetch
from rest_framework.permissions import AllowAny
from django.core.cache import cache
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination

from .models import Category, Subcategory, Product, Banner, ProductType
from .serializers import (
    CategorySerializer, ProductSerializer, CategoryDetailSerializer,
    BannerSerializer, ProductDetailSerializer, CategoryListSerializer,
    LatestProductSerializer, ProductSearchSerializer, ProductTypeDetailSerializer
)
from rest_framework.pagination import PageNumberPagination
from order_app.models import OrderProduct

class ProductPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class CategoryAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    @method_decorator(cache_page(60 * 5))  # Cache for 15 minutes
    def list(self, request: Request):
        cache_key = 'category_list'
        categories = cache.get(cache_key)
        
        if not categories:
            categories = (
                Category.objects
                .prefetch_related('subcategories')
                .order_by("name")
            )
            cache.set(cache_key, categories, 60 * 5)
            
        serializer = CategorySerializer(categories, many=True)
        return Response({"data": serializer.data, "success": True})
    
    def retrieve(self, request: Request, pk=None):
        cache_key = f'category_detail_{pk}'
        response_data = cache.get(cache_key)
        
        if not response_data:
            try:
                category = (
                    Category.objects
                    .prefetch_related('subcategories')
                    .get(public_id=pk)
                )
            except Category.DoesNotExist:
                return Response(
                    {"error": "Category not found.", "success": False}, 
                    status=status.HTTP_404_NOT_FOUND
                )
                
            serializer = CategoryDetailSerializer(category)
            response_data = {"data": serializer.data, "success": True}
            cache.set(cache_key, response_data, 60 * 5)  # Cache for 15 minutes
            
        return Response(response_data)

class SubCategoryAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def retrieve(self, request: Request, cat: str, pk: str):
        cache_key = f'subcategory_{cat}_{pk}_{request.query_params.get("page", 1)}'
        response_data = cache.get(cache_key)
        
        if not response_data:
            sub_category = (
                Subcategory.objects
                .select_related('category')
                .prefetch_related(
                    Prefetch(
                        'products',
                        queryset=Product.objects.prefetch_related(
                            'images',
                            'product_type'
                        )
                    )
                )
                .filter(public_id=pk, category__public_id=cat)
                .first()
            )
            
            if not sub_category:
                return Response(
                    {"error": "Subcategory not found.", "success": False},
                    status=status.HTTP_404_NOT_FOUND
                )

            products = sub_category.products.all()
            paginator = ProductPagination()
            page = paginator.paginate_queryset(products, request)
            
            serializer = ProductSerializer(page, many=True, context={"request": request})
            
            response_data = {
                "data": {
                    "next": paginator.get_next_link(),
                    "prev": paginator.get_previous_link(),
                    "results": serializer.data,
                    "sub_category": sub_category.name,
                    "page_number": request.query_params.get('page', 1),
                    "page_size": len(serializer.data),
                    "total_pages": paginator.page.paginator.num_pages
                },
                "success": True
            }
            cache.set(cache_key, response_data, 60 * 5)  # Cache for 5 minutes
            
        return Response(response_data)

class ProductAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]
    def list(self, request, subcat_id=None):
        queryset = Product.objects.all()

        if subcat_id:
            queryset = queryset.filter(subcategory__public_id=subcat_id)

        serializer = ProductSerializer(queryset, many=True)

        return Response({"data": serializer.data, "success": True})
    
    def retrieve(self, request: Request, subcat_id: str, pk: str):
        cache_key = f'product_detail_{subcat_id}_{pk}'
        response_data = cache.get(cache_key)
        
        if not response_data:
            product = (
                Product.objects
                .select_related('subcategory')
                .prefetch_related(
                    'images',
                    'product_type',
                    'specifications',
                    'features'
                )
                .filter(public_id=pk, subcategory__public_id=subcat_id)
                .first()
            )
            
            if not product:
                return Response(
                    {"error": "Product not found.", "success": False},
                    status=status.HTTP_404_NOT_FOUND
                )

            serializer = ProductDetailSerializer(product, context={"request": request})
            response_data = {"data": serializer.data, "success": True}
            cache.set(cache_key, response_data, 60 * 5)  # Cache for 5 minutes
            
        return Response(response_data)

class ProductTypeAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def retrieve(self, request: Request, pk: str):
        cache_key = f'product_type_{pk}'
        response_data = cache.get(cache_key)
        
        if not response_data:
            product = (
                ProductType.objects
                .select_related('product')
                .filter(pk=pk)
                .first()
            )
            
            if not product:
                return Response(
                    {"error": "Product not found.", "success": False},
                    status=status.HTTP_404_NOT_FOUND
                )

            serializer = ProductTypeDetailSerializer(product, context={"request": request})
            response_data = {"data": serializer.data, "success": True}
            cache.set(cache_key, response_data, 60 * 5)  # Cache for 5 minutes
            
        return Response(response_data)


class BannerAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]
    
    @method_decorator(cache_page(60 * 30))  # Cache for 30 minutes
    def list(self, request: Request):
        banners = Banner.objects.all().order_by('position')
        
        grouped_banners = {}
        for banner in banners:
            if banner.image:
                position = banner.position
                grouped_banners.setdefault(position, []).append(
                    BannerSerializer(banner).data
                )

        return Response({
            "success": True,
            "data": grouped_banners
        })

class LatestProductAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    @method_decorator(cache_page(60 * 5))  # Cache for 5 minutes
    def list(self, request: Request):
        products = (
            Product.objects
            .prefetch_related('images', 'product_type')
            .select_related('subcategory', 'subcategory__category')
            .order_by("-created_at")[:10]
        )

        serializer = LatestProductSerializer(
            products, 
            many=True, 
            context={"request": request}
        )
        return Response({
            "data": serializer.data,
            "success": True
        })

class BestProductAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    @method_decorator(cache_page(60 * 30))  # Cache for 30 minutes
    def list(self, request: Request):
        cache_key = 'best_products'
        response_data = cache.get(cache_key)
        
        if not response_data:
            best_selling_products = (
                OrderProduct.objects
                .values('product')
                .annotate(total_quantity=Sum('quantity'))
                .order_by('-total_quantity')[:5]
            )
            
            product_ids = [item['product'] for item in best_selling_products]
            products = (
                Product.objects
                .prefetch_related('images', 'product_type')
                .select_related('subcategory', 'subcategory__category')
                .filter(id__in=product_ids)
            )
            
            serializer = LatestProductSerializer(
                products, 
                many=True, 
                context={"request": request}
            )
            response_data = {"data": serializer.data, "success": True}
            cache.set(cache_key, response_data, 60 * 30)
            
        return Response(response_data)


class ProductSearchViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    
    def list(self, request):
        query = request.query_params.get('search', None)
        page_number = request.query_params.get('page', 1)
        if query:
            products = Product.objects.filter(
                Q(name__icontains=query) | Q(description__icontains=query)
            )
        else:
            products = Product.objects.none()
            
        # Apply pagination
        paginator = ProductPagination()
        paginated_products = paginator.paginate_queryset(products, request)

        serializer = ProductSearchSerializer(paginated_products, many=True, context={"request": request})
        response_data = {
            "data": {
                    "next": paginator.get_next_link(),
                    "prev": paginator.get_previous_link(),
                    "results": serializer.data,
                    "page_number": page_number,
                    "page_size": len(serializer.data),
                    "total_pages": paginator.page.paginator.num_pages
                },
            "success": True
        }
        
        return Response(response_data, status=status.HTTP_200_OK)

class CategoryListAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    @method_decorator(cache_page(60 * 5))
    def list(self, request: Request):
        cache_key = 'category_list2'
        categories = cache.get(cache_key)
        
        if not categories:
            categories = (
                Category.objects
                .prefetch_related('subcategories')
                .order_by("name")
            )
            cache.set(cache_key, categories, 60 * 5)
            
        serializer = CategoryListSerializer(categories, many=True)
        response_data = {
            "data": serializer.data,
            "success": True
        }
        return Response(response_data, status=status.HTTP_200_OK)



@method_decorator(cache_page(60 * 2), name="list")
class AllProductAPIView(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]

    queryset = (
        Product.objects
        .select_related("subcategory", "subcategory__category")
        .prefetch_related("images", "product_type", "specifications", "features")
        .order_by("-created_at")
    )

    serializer_class = ProductSerializer

# --- Backend Pagination (inside views.py) ---

# class ProductPagination(PageNumberPagination):
#     page_size = 10                         # default items per page
#     page_size_query_param = "page_size"    # ?page_size=20
#     max_page_size = 100


# @method_decorator(cache_page(60 * 2), name="list")
# class AllProductAPIView(viewsets.ReadOnlyModelViewSet):
#     permission_classes = [AllowAny]
#     serializer_class = ProductSerializer
#     pagination_class = ProductPagination

#     queryset = (
#         Product.objects
#         .select_related("subcategory", "subcategory__category")
#         .prefetch_related("images", "product_type", "specifications", "features")
#         .order_by("-created_at")
#     )