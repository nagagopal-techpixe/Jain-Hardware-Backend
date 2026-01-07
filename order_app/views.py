from uuid import uuid4
from rest_framework import status
from django.db import transaction
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.request import Request
from order_app.models import Cart, CartItem, OrderProduct, OrderAddress, Orders
from product_app.models import Product, ProductType
from auth_app.models import Address
from order_app.serializers import CartSerializer, CartItemSerializer, OrdersSerializer, OrderAddressSerializer

class CartAPIView(APIView):
    permission_classes = [IsAuthenticated]

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer

class CartAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, cart_item_id=None):
        user = request.user

        # 🔹 CASE 1: get single cart item
        if cart_item_id is not None:
            try:
                item = CartItem.objects.get(
                    id=cart_item_id,
                    cart__user=user
                )
                serializer = CartItemSerializer(item)
                return Response({
                    "success": True,
                    "data": serializer.data
                }, status=status.HTTP_200_OK)

            except CartItem.DoesNotExist:
                return Response({
                    "success": False,
                    "message": "Cart item not found"
                }, status=status.HTTP_404_NOT_FOUND)

        # 🔹 CASE 2: get full cart
        cart, _ = Cart.objects.get_or_create(user=user)
        serializer = CartSerializer(cart)
        return Response({
            "success": True,
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    def post(self, request: Request):
        try:
            user = request.user
            data = request.data
            product_type_id = data.get("product_type_id")
            quantity = data.get("quantity")
            
            if not product_type_id or not quantity:
                return Response({
                    "success": False,
                    "message": "Data required !"
                },status=status.HTTP_400_BAD_REQUEST)
                
            try:
                product_type = ProductType.objects.get(id=product_type_id)
            except ProductType.DoesNotExist:
                return Response({
                    "success": False,
                    "message": "Product not found !"
                },status=status.HTTP_400_BAD_REQUEST)
            
            if int(quantity) > product_type.stock_quantity:
                return Response({
                    "success": False,
                    "message": f"Can only add {str(product_type.stock_quantity)} items !"
                },status=status.HTTP_400_BAD_REQUEST)
                
            cart, created = Cart.objects.get_or_create(user=user)
            
            cart_item = CartItem.objects.filter(
                cart = cart,
                product_type = product_type,
                currency = product_type.currency,
            ).last()
            
            if cart_item:
                cart_item.quantity = cart_item.quantity + quantity
                cart_item.save()
            else:
                cart_item = CartItem.objects.create(
                        cart = cart,
                        quantity = quantity,
                        product_type = product_type,
                        currency = product_type.currency,
                )
            
            # item_effective_price = cart_item.get_effective_price()
            # cart.total_price = cart.total_price + item_effective_price
            # cart.save()
            
            serializer= CartItemSerializer(cart_item)
            
            response = {
                        "data": serializer.data,
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        
    def delete(self, request: Request, cart_item_id: int = None):
        try:
            user = request.user
            cart, created = Cart.objects.get_or_create(user=user)
            try:
                cart_item = CartItem.objects.get(cart=cart, id=cart_item_id)
            except CartItem.DoesNotExist:
                return Response({
                    "success": False,
                    "message": "Item not found !"
                },status=status.HTTP_400_BAD_REQUEST)
            
            cart_item.delete()
            # cart.total_price = cart.total_price - item_effective_price
            # cart.save()
            
            response = {
                        "message": "Deleted successfully !",
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        
    def patch(self, request: Request, cart_item_id: int = None):
        try:
            user = request.user
            data = request.data
            cart, created = Cart.objects.get_or_create(user=user)
            try:
                cart_item = CartItem.objects.get(cart=cart, id=cart_item_id)
            except CartItem.DoesNotExist:
                return Response({
                    "success": False,
                    "message": "Item not found !"
                },status=status.HTTP_400_BAD_REQUEST)
            
            
            if "product_type_id" in data:
                product_type_id = data.get("product_type_id")
                try:
                    product_type = ProductType.objects.get(id=product_type_id)
                except ProductType.DoesNotExist:
                    return Response({
                        "success": False,
                        "message": "Product not found !"
                    },status=status.HTTP_400_BAD_REQUEST)
                cart_item.product_type = product_type
                cart_item.save()
            
            if "quantity" in data:
                try:
                    quantity = int(data.get("quantity"))
                except ValueError:
                     return Response({
                        "success": False,
                        "message": "Quantity must be a number"
        }, status=status.HTTP_400_BAD_REQUEST)

                if quantity > 0:
                  if quantity > cart_item.product_type.stock_quantity:
                      return Response({
                        "success": False,
                         "message": f"Can only add {cart_item.product_type.stock_quantity} items !"
                      }, status=status.HTTP_400_BAD_REQUEST)
                  cart_item.quantity = quantity
                  cart_item.save()

            
            serializer= CartItemSerializer(cart_item)
            response = {
                        "data": serializer.data,
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
        
class OrderAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, order_id: str = None):
        try:
            user = request.user
            if order_id:
                try:
                    order = Orders.objects.get(user=user, order_id=order_id)
                    serializer = OrdersSerializer(order)
                except Orders.DoesNotExist:
                    return Response({
                        "success": False,
                        "message": "Order not found !"
                    },status=status.HTTP_400_BAD_REQUEST)
            else:
                orders = Orders.objects.filter(user=user).order_by("-created_at").all()   
                serializer = OrdersSerializer(orders, many=True) 
            
            response = {
                        "data": serializer.data,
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
            user = request.user
            data = request.data
            cart_item_ids = data.get("cart_item_ids", [])
            address_id = data.get("address_id")
            
            if not address_id:
                return Response({
                    "success": False,
                    "message": "Data required !"
                },status=status.HTTP_400_BAD_REQUEST)
                
            try:
                address = Address.objects.get(id=address_id)
            except ProductType.DoesNotExist:
                return Response({
                    "success": False,
                    "message": "Address not found !"
                },status=status.HTTP_400_BAD_REQUEST)
                
            cart, created = Cart.objects.get_or_create(user=user)
            
            cart_items = CartItem.objects.filter(
                cart=cart
            ).all()
            
            excluded_items = []
            included_items = []
            total_price = 0
            for cart_item in cart_items:
                product_type = cart_item.product_type
                if cart_item.quantity > product_type.stock_quantity:
                    excluded_items.append(cart_item)
                else:
                    included_items.append(cart_item)
                    total_price += cart_item.get_effective_price()
            
            if excluded_items:
                return Response({
                    "success": False,
                    "message": "Some of the items are out of stock !"
                },status=status.HTTP_400_BAD_REQUEST)
            if not included_items:
                return Response({
                    "success": False,
                    "message": "No items found !"
                },status=status.HTTP_400_BAD_REQUEST)
            
            with transaction.atomic():
                order_address = OrderAddress.objects.create(
                    name=address.name,
                    email=address.email,
                    phone = address.phone,
                    address = address.address,
                    city = address.city,
                    state = address.state,
                    country = address.country,
                    zip_code = address.zip_code
                )
                order = Orders.objects.create(
                    order_id = str(uuid4()),
                    total_price = total_price,
                    currency = included_items[0].currency,
                    user = user,
                    address = order_address
                )
                for cart_item in included_items:
                    product_type = cart_item.product_type
                    order_product = OrderProduct.objects.create(
                        product = product_type.product,
                        product_type = product_type,
                        quantity = cart_item.quantity,
                        single_price = product_type.price,
                        currency = cart_item.currency,
                        discount = cart_item.get_discount(),
                        order = order
                    )
                    product_type.stock_quantity = product_type.stock_quantity - cart_item.quantity
                    product_type.save()
            
            cart_items.delete()
                    
            serializer = OrdersSerializer(order)
            response = {
                        "data": serializer.data,
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request: Request, order_id: str = None):
        try:
            user = request.user
            data = request.data
            
            try:
                order = Orders.objects.get(user=user, order_id=order_id)
            except Orders.DoesNotExist:
                return Response({
                    "success": False,
                    "message": "Order not found !"
                },status=status.HTTP_400_BAD_REQUEST)
                
            if order.status in ("Shipped", "On The Way", "Delivered", "Cancelled"):
                return Response({
                    "success": False,
                    "message": f"Can't update order, order is already {order.status} !"
                },status=status.HTTP_400_BAD_REQUEST)
                
            if "status" in data:
                order_status = data.get("status")
                if order_status == "Cancelled":
                    order.status = order_status
                    order.save()
                    
            if "address" in data:
                address_data = data.get("address")
                address = OrderAddressSerializer(order.address, data=address_data, partial=True)
                if address.is_valid(raise_exception=True):
                    address.save()
            
            serializer = OrdersSerializer(order)  
            response = {
                        "data": serializer.data,
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
        except:
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)


class GuestOrderAPIView(APIView):
    permission_classes = [AllowAny]
            
    def post(self, request: Request):
        try:
            data = request.data
            cart_items = data.get("items", [])
            address_data = data.get("address")
            
            if not address_data:
                return Response({
                    "success": False,
                    "message": "Data required !"
                },status=status.HTTP_400_BAD_REQUEST)
            
            excluded_items = []
            included_items = []
            total_price = 0
            for cart_item in cart_items.values():
                product_type = cart_item.get("product_type")
                if cart_item.get("quantity") > product_type.get("stock_quantity"):
                    excluded_items.append(cart_item)
                else:
                    included_items.append(cart_item)
                    total_price += float(cart_item.get("total_price"))
            
            if excluded_items:
                return Response({
                    "success": False,
                    "message": "Some of the items are out of stock !"
                },status=status.HTTP_400_BAD_REQUEST)
            if not included_items:
                return Response({
                    "success": False,
                    "message": "No items found !"
                },status=status.HTTP_400_BAD_REQUEST)
            
            with transaction.atomic():
                order_address = OrderAddress.objects.create(
                    name=address_data.get("name"),
                    email=address_data.get("email"),
                    phone = address_data.get("phone"),
                    address = address_data.get("address"),
                    city = address_data.get("city"),
                    state = address_data.get("state"),
                    country = address_data.get("country"),
                    zip_code = address_data.get("zip_code")
                )
                order = Orders.objects.create(
                    order_id = str(uuid4()),
                    total_price = total_price,
                    currency = included_items[0].get("currency"),
                    address = order_address
                )
                for cart_item in included_items:
                    product_type = cart_item.get("product_type")
                    product_type = ProductType.objects.get(id=product_type.get("id"))
                    order_product = OrderProduct.objects.create(
                        product = product_type.product,
                        product_type = product_type,
                        quantity = cart_item.get("quantity"),
                        single_price = product_type.price,
                        currency = product_type.currency,
                        discount = product_type.product.discount_regular,
                        order = order
                    )
                    product_type.stock_quantity = product_type.stock_quantity - cart_item.get("quantity")
                    product_type.save()
            
            serializer = OrdersSerializer(order)
            response = {
                        "data": serializer.data,
                        "success":True
                }
            return Response(data=response, status=status.HTTP_200_OK)
        except Exception as error:
            print(error)
            return Response({
                "success": False,
                "message": "Something wrong happened, try again !"
            },status=status.HTTP_400_BAD_REQUEST)
