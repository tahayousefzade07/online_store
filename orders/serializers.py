from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = (
            'id',
            'product',
            'product_title',
            'unit_price',
            'quantity',
            'subtotal',
        )


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            'id',
            'items',
            'total_price',
            'status',
            'created_at',
            'updated_at',
        )


class SellerOrderSerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            'id',
            'items',
            'total_price',
            'status',
            'created_at',
            'updated_at'
        )

    def get_items(self, obj):
        seller = self.context['request'].user

        seller_items = obj.items.filter(
            product__seller=seller
        )

        return OrderItemSerializer(
            seller_items,
            many=True
        ).data


class SellerOrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            Order.Status.PROCESSING,
            Order.Status.SHIPPED,
            Order.Status.DELIVERED
        ]
    )