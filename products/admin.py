from django.contrib import admin
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'parent')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'category',
        'parent_category',
        'price',
        'is_active',
    )

    @admin.display(description='Parent Category')
    def parent_category(self, obj):
        return obj.category.parent