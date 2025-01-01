from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.request import Request
from django.contrib.auth import authenticate,login
from auth_app.tokens import create_jwt_pair_for_user
from auth_app.serializers import RegistrationSerializer, UserSerializer, AddressSerializer
from auth_app.models import Address
from order_app.models import Cart

class RegistrationAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, format='json'):
        data = request.data.copy()
        serializer = RegistrationSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()
            if user:
                login(request, user)
                tokens = create_jwt_pair_for_user(user)
                serialized = UserSerializer(user)
                cart = Cart.objects.create(user=user)
                
                data = {
                    "user":serialized.data,
                    "tokens":tokens
                }
                return Response({
                        "data": data,
                        "success": True
                    },status=status.HTTP_201_CREATED)

        return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request: Request):
        try:
            email = request.data.get("email")
            password = request.data.get("password")
            user = authenticate(username=email, password=password)

            if user is not None:
                login(request, user)
                serialized = UserSerializer(user)
                tokens = create_jwt_pair_for_user(user)
                response = {
                        "data": {
                            "user":serialized.data,
                            "tokens":tokens
                            },
                        "message": "Login Successfull",
                        "success":True
                }
                return Response(data=response, status=status.HTTP_200_OK)

            else:
                return Response(data={"message": "Invalid email or password","success": False})
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        
    def get(self, request: Request):
        content = {"user": str(request.user), "auth": str(request.auth)}

        return Response(data={
                "data": content,
                "success": True
            }, status=status.HTTP_200_OK)
        
        
class UserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: Request):
        try:
            user = request.user
            serialized = UserSerializer(user)
            response = {
                        "data": serialized.data,
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        
        
class AddressView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: Request):
        try:
            user = request.user
            addresses = Address.objects.filter(user=user).order_by("-updated_at")
            serialized = AddressSerializer(addresses, many=True)
            
            response = {
                        "data": serialized.data,
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        
    def post(self, request: Request):
        try:
            data = request.data
            serializer = AddressSerializer(data=data, context={"request": request})
            
            if serializer.is_valid():
                address = serializer.save()
                response = {
                            "data": serializer.data,
                            "success":True
                    }
                return Response(data=response, status=status.HTTP_200_OK)
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        
    def patch(self, request: Request, pk = None):
        try:
            user = request.user
            data = request.data
            try:
                address = Address.objects.get(user=user, pk=pk)
            except Address.DoesNotExist:
                return Response({"error": "Address not found.", "success": False}, status=status.HTTP_404_NOT_FOUND)
            
            serializer = AddressSerializer(address, data=data, partial=True)
            if serializer.is_valid():
                address = serializer.save()
                response = {
                            "data": serializer.data,
                            "success":True
                    }
                return Response(data=response, status=status.HTTP_200_OK)
            
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        
    def delete(self, request: Request, pk = None):
        try:
            user = request.user
            try:
                address = Address.objects.get(user=user, pk=pk)
            except Address.DoesNotExist:
                return Response({"error": "Address not found.", "success": False}, status=status.HTTP_404_NOT_FOUND)
            
            address.delete()
            
            response = {
                        "message": "Address deleted successfully !",
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
            
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        