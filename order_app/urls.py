from django.urls import include, path,re_path
from order_app.views import CartAPIView, OrderAPIView, GuestOrderAPIView

urlpatterns = [
        path("order/", OrderAPIView.as_view(), name="OrderAPIView"),
        path("guest-order/", GuestOrderAPIView.as_view(), name="GuestOrderAPIView"),
        path("order/<str:order_id>/", OrderAPIView.as_view(), name="OrderAPIView"),
        path('cart/', CartAPIView.as_view(), name = 'CartAPIView' ),
        path("cart/<int:cart_item_id>/", CartAPIView.as_view(), name="CartItemAPIView"),
]