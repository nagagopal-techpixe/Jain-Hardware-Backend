from django.urls import include, path,re_path
from product_app.views import CategoryAPIView, SubCategoryAPIView, AllProductAPIView,BannerAPIView, ProductAPIView, CategoryListAPIView, LatestProductAPIView, BestProductAPIView, ProductSearchViewSet, ProductTypeAPIView
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'best-product', BestProductAPIView, basename='BestProductAPIView')
router.register(r'latest-product', LatestProductAPIView, basename='LatestProductAPIView')
router.register(r'category', CategoryAPIView, basename='Category')
router.register(r'category-list', CategoryListAPIView, basename='CategoryListAPIView')
router.register(r'sub-category/(?P<cat>[^/.]+)', SubCategoryAPIView, basename='SubCategoryAPIView')
router.register(r'all-products', AllProductAPIView, basename='AllProducts')
# router.register(r'product/(?P<subcat_id>[^/.]+)', ProductAPIView, basename='ProductAPIView')
router.register(r'product-type', ProductTypeAPIView, basename='ProductTypeAPIView')
router.register(r'product-search', ProductSearchViewSet, basename='ProductSearchViewSet')
router.register(r'banner', BannerAPIView, basename='Banner')


urlpatterns = router.urls