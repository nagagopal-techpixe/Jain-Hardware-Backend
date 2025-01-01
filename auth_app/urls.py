from django.urls import include, path,re_path
from auth_app.views import RegistrationAPIView, LoginView, UserView, AddressView

urlpatterns = [
        path('register/', RegistrationAPIView.as_view(), name = 'Register' ),
        path("login/", LoginView.as_view(), name="login"),
        path("user/", UserView.as_view(), name="UserView"),
        path("address/", AddressView.as_view(), name="AddressView"),
        path("address/<int:pk>/", AddressView.as_view(), name="AddressView"),
]