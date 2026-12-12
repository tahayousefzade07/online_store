from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    parent = serializers.StringRelatedField(read_only=True)

    parent_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='parent',
        write_only=True,
        required=False,
        allow_null=True
    )

    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = (
            'id',
            'title',
            'description',
            'parent',
            'parent_id',
            'subcategories',
        )

    def get_subcategories(self, obj):
        children = obj.subcategories.all()
        return CategorySerializer(children, many=True).data

    def validate(self, attrs):
        parent = attrs.get(
            'parent',
            self.instance.parent if self.instance else None
        )

        if self.instance and parent:
            if parent.pk == self.instance.pk:
                raise serializers.ValidationError({
                    'parent_id': 'A category cannot be its own parent.'
                })

            ancestor = parent
            visited = set()

            while ancestor:
                if ancestor.pk in visited:
                    break

                visited.add(ancestor.pk)

                if ancestor.pk == self.instance.pk:
                    raise serializers.ValidationError({
                        'parent_id': 'Circular category relationship is not allowed.'
                    })

                ancestor = ancestor.parent

        return attrs


class ProductSerializer(serializers.ModelSerializer):

    seller = serializers.StringRelatedField(read_only=True)

    category = CategorySerializer(read_only=True)

    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True
    )

    parent_product = serializers.StringRelatedField(read_only=True)

    parent_product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='parent_product',
        write_only=True,
        required=False,
        allow_null=True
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
            'parent_product',
            'parent_product_id',
        )
        read_only_fields = (
            'id',
            'seller',
            'created_at',
            'updated_at',
        )


    def validate_title(self, value):

        if not value.strip():
            raise serializers.ValidationError(
                'Product title cannot be empty.'
            )
        return value


    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Price must be greater than zero.'
            )

        return value


    def validate(self, attrs):
        parent = attrs.get(
            'parent_product',
            self.instance.parent_product if self.instance else None
        )

        if self.instance and parent:
            if parent.pk == self.instance.pk:
                raise serializers.ValidationError({
                    'parent_product': 'A product cannot be its own parent.'
                })

            ancestor = parent

            while ancestor:
                if ancestor.pk == self.instance.pk:
                    raise serializers.ValidationError({
                        'parent_product': 'Circular product relationship is not allowed.'
                    })

                ancestor = ancestor.parent_product

        return attrs