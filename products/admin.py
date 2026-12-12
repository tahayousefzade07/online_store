from django.contrib import admin
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'parent_category')



@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'category',
        'parent_category',
        'parent_product',
        'price',
        'is_active',
    )

    @admin.display(description='Parent Category')
    def parent_category(self, obj):
        return obj.category.parent_category