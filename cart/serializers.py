from rest_framework import serializers
from .models import Cart, CartItem, Product


class CartItemSerializer(serializers.ModelSerializer):

    product_title = serializers.CharField(
        source='product.title',
        read_only=True
    )

    product_price = serializers.IntegerField(
        source='product.price',
        read_only=True
    )

    class Meta:
        model = CartItem
        fields = (
            'id',
            'product',
            'product_title',
            'product_price',
            'quantity',
        )


class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = (
            'id',
            'items',
            'created_at',
            'updated_at',
        )


class CartItemCreateSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True)
    )
    quantity = serializers.IntegerField(
        default=1,
        min_value=1
    )


class CartItemUpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(
        min_value=1
    )    