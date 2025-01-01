from rest_framework.views import APIView
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework import status
from django.db.models import Sum
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny
from .models import Category, Subcategory, ProductType, Product, Banner
from .serializers import CategorySerializer, ProductSerializer, CategoryDetailSerializer, BannerSerializer, ProductDetailSerializer, CategoryListSerializer, LatestProductSerializer
from rest_framework.pagination import PageNumberPagination
from order_app.models import OrderProduct


class CategoryAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def list(self, request: Request):
        categories = Category.objects.order_by("name")
        serializer = CategorySerializer(categories, many=True)
        response_data = {
            "data": serializer.data,
            "success": True
        }
        return Response(response_data, status=status.HTTP_200_OK)
    
    def retrieve(self, request: Request, pk=None):
        try:
            category = Category.objects.get(public_id=pk)
        except Category.DoesNotExist:
            return Response({"error": "Category not found.", "success": False}, status=status.HTTP_404_NOT_FOUND)
            
        serializer = CategoryDetailSerializer(category)
        response_data = {
            "data": serializer.data,
            "success": True
        }
        return Response(response_data, status=status.HTTP_200_OK)

class ProductPagination(PageNumberPagination):
    page_size = 10  # Customize page size here if needed
    page_size_query_param = 'page_size'  # Allow client to set page size
    max_page_size = 100  # Limit the maximum page size


class SubCategoryAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def retrieve(self, request: Request, cat: str, pk: str):
        sub_category = Subcategory.objects.filter(public_id=pk, category__public_id=cat).last()
        
        if not sub_category:
            return Response({"error": "Subcategory not found.", "success": False}, status=status.HTTP_404_NOT_FOUND)
        page_number = request.query_params.get('page', 1)
        
        products = getattr(sub_category, "products", Product.objects.none()).all()
        unique_product_type_names = ProductType.objects.filter(product__in=products).values_list('name', flat=True).distinct()
        # Apply pagination
        paginator = ProductPagination()
        paginated_products = paginator.paginate_queryset(products, request)

        serializer = ProductSerializer(paginated_products, many=True, context={"request": request})
        response_data = {
            "data": {
                    "next": paginator.get_next_link(),
                    "prev": paginator.get_previous_link(),
                    "results": serializer.data,
                    "product_types": unique_product_type_names,
                    "page_number": page_number,
                    "page_size": len(serializer.data),
                    "total_pages": paginator.page.paginator.num_pages
                },
            "success": True
        }
        return Response(response_data, status=status.HTTP_200_OK)

class ProductAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def retrieve(self, request: Request, subcat_id: str, pk: str):
        product = Product.objects.filter(public_id=pk, subcategory__public_id=subcat_id).last()
        if not product:
            return Response({"error": "Product not found.", "success": False}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductDetailSerializer(product, context={"request": request})
        response_data = {
            "data": serializer.data,
            "success": True
        }
        return Response(response_data, status=status.HTTP_200_OK)

class BannerAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]
    
    def list(self, request: Request):
        # Query all banners
        banners = Banner.objects.all().order_by('position')

        # Group by position
        grouped_banners = {}
        for banner in banners:
            if not banner.image:
                continue
            position = banner.position
            grouped_banners.setdefault(position, []).append(BannerSerializer(banner).data)

        response_data = {
            "success": True,
            "data": grouped_banners
        }
        return Response(response_data, status=status.HTTP_200_OK)
    
    
class CategoryListAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def list(self, request: Request):
        categories = Category.objects.order_by("name")
        serializer = CategoryListSerializer(categories, many=True)
        response_data = {
            "data": serializer.data,
            "success": True
        }
        return Response(response_data, status=status.HTTP_200_OK)
    
    
class LatestProductAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def list(self, request: Request):            
        products = Product.objects.order_by("-created_at").all()[:10]

        # Apply pagination
        serializer = LatestProductSerializer(products, many=True, context={"request": request})
        response_data = {
            "data": serializer.data,
            "success": True
        }
        return Response(response_data, status=status.HTTP_200_OK)

class BestProductAPIView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def list(self, request: Request):            
        best_selling_products = (
                OrderProduct.objects
                .values('product')  # Group by product
                .annotate(total_quantity=Sum('quantity'))  # Sum the quantities
                .order_by('-total_quantity')  # Order by total quantity sold, descending
            )[:5] 
        product_ids = [item['product'] for item in best_selling_products]

        products = Product.objects.filter(id__in=product_ids)
        serializer = LatestProductSerializer(products, many=True, context={"request": request})
        response_data = {
            "data": serializer.data,
            "success": True
        }
        return Response(response_data, status=status.HTTP_200_OK)
