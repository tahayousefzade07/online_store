from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError

from django.db.models import F
from django.utils import timezone

from products.models import Product

from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemCreateSerializer, CartItemUpdateSerializer

from users.permissions import IsCustomer


class CartView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self, request):
        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        serializer = CartSerializer(cart)

        return Response(serializer.data)


    def post(self, request):
        input_serializer = CartItemCreateSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        product = input_serializer.validated_data['product']
        quantity = input_serializer.validated_data['quantity']

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            CartItem.objects.filter(id=item.id).update(
                quantity=F('quantity') + quantity,
                updated_at=timezone.now()
            )

        output_serializer = CartSerializer(cart)

        return Response(
            output_serializer.data,
            status=status.HTTP_201_CREATED
        )

    def delete(self, request):
        try:
            cart = Cart.objects.get(user=request.user)
        except Cart.DoesNotExist:
            return Response(
                {'detail': 'Your cart is already empty.'},
                status=status.HTTP_200_OK
            )

        cart.items.all().delete()

        return Response(
            {'detail': 'Cart cleared successfully.'},
            status=status.HTTP_200_OK
        )


class CartItemDetailView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def patch(self, request, item_id):
        serializer = CartItemUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            item = CartItem.objects.get(
                id=item_id,
                cart__user=request.user
            )
        except CartItem.DoesNotExist:
            raise ValidationError('Cart item not found.')

        item.quantity = serializer.validated_data['quantity']
        item.save()

        cart_serializer = CartSerializer(item.cart)

        return Response(cart_serializer.data)

    def delete(self, request, item_id):
        try:
            item = CartItem.objects.get(
                id=item_id,
                cart__user=request.user
            )
        except CartItem.DoesNotExist:
            raise ValidationError('Cart item not found.')

        item.delete()

        return Response(
            {'detail': 'Product removed from cart.'},
            status=status.HTTP_200_OK
        )