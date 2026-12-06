from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):

    seller = serializers.StringRelatedField(read_only=True)

    category = CategorySerializer(read_only=True)

    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True
    )

    class Meta:
        model = Product
        fields = (
            'id',
            'seller',
            'category',
            'category_id',
            'title',
            'description',
            'price',
            'image',
            'is_active',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'id',
            'seller',
            'created_at',
            'updated_at',
        )