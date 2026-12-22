from django.db import transaction
from django.db.models import F
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from products.models import Product
from users.permissions import IsCustomer
from cart.models import Cart
from .models import Order, OrderItem
from .serializers import OrderSerializer


class OrderCreateView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    @transaction.atomic
    def post(self, request):

        try:
            cart = Cart.objects.get(user=request.user)
        except Cart.DoesNotExist:
            return Response(
                {'detail': 'Your cart is empty.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_items = cart.items.select_related('product')

        inactive_items = cart_items.filter(
            product__is_active=False
        )

        if inactive_items.exists():
            return Response(
                {
                    'detail': 'Your cart contains inactive products.',
                    'inactive_products': [
                        item.product.title for item in inactive_items
                    ]
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not cart_items.exists():
            return Response(
                {'detail': 'Your cart is empty.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        insufficient_items = [
            item for item in cart_items
            if item.quantity > item.product.stock]

        if insufficient_items:
            return Response(
                {
                    'detail': 'Insufficient product stock.',
                    'products': [
                        {
                            'product': item.product.title,
                            'requested': item.quantity,
                            'available': item.product.stock
                        }
                        for item in insufficient_items
                    ]
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        total_price = 0

        for item in cart_items:
            total_price += item.product.price * item.quantity

        order = Order.objects.create(
            user=request.user,
            total_price=total_price
        )

        for item in cart_items:

            updated = Product.objects.filter(
                id=item.product.id,
                stock__gte=item.quantity).update(stock=F('stock') - item.quantity)

            if updated == 0:
                raise ValidationError(
                    f'Insufficient stock for {item.product.title}.'
                )

            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_title=item.product.title,
                unit_price=item.product.price,
                quantity=item.quantity
            )

        cart.items.all().delete()

        serializer = OrderSerializer(order)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


class OrderListView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self, request):
        orders = Order.objects.filter(
            user=request.user
        ).prefetch_related('items').order_by('-created_at')

        serializer = OrderSerializer(orders, many=True)

        return Response(serializer.data)


class OrderDetailView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self, request, order_id):
        try:
            order = Order.objects.prefetch_related(
                'items'
            ).get(
                id=order_id,
                user=request.user
            )
        except Order.DoesNotExist:
            return Response(
                {'detail': 'Order not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = OrderSerializer(order)

        return Response(serializer.data)


class OrderCancelView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]
        
    @transaction.atomic
    def post(self, request, order_id):
        try:
            order = Order.objects.select_for_update().get(
                id=order_id,
                user=request.user
            )
        except Order.DoesNotExist:
            return Response(
                {'detail': 'Order not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if order.status != Order.Status.PENDING:
            return Response(
                {'detail': 'Only pending orders can be cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        for item in order.items.select_related('product'):
            if item.product:
                Product.objects.filter(
                    id=item.product.id
                ).update(
                    stock=F('stock') + item.quantity
                )

        order.status = Order.Status.CANCELLED
        order.save()

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)