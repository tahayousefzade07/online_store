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