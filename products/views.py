from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.pagination import PageNumberPagination

from users.permissions import IsSeller

from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer

class ProductPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50

class ProductListCreateView(APIView):

    def get_permissions(self):
        if self.request.method == 'POST':
            permission_classes = [IsAuthenticated, IsSeller]
        else:
            permission_classes = [AllowAny]

        return [permission() for permission in permission_classes]


    def get(self, request):
        products = Product.objects.filter(is_active=True)

        # Search
        search = request.query_params.get('search')

        if search:
            products = products.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search)
            )

        # Category Filter
        category_id = request.query_params.get('category')

        if category_id:
            products = products.filter(category_id=category_id)

        # Minimum Price
        min_price = request.query_params.get('min_price')

        if min_price:
            products = products.filter(price__gte=min_price)

        # Maximum Price
        max_price = request.query_params.get('max_price')

        if max_price:
            products = products.filter(price__lte=max_price)

        # Ordering
        ordering = request.query_params.get('ordering')

        allowed_fields = [
            'price',
            '-price',
            'created_at',
            '-created_at',
        ]

        if ordering in allowed_fields:
            products = products.order_by(ordering)


        paginator = ProductPagination()

        page = paginator.paginate_queryset(products, request)

        serializer = ProductSerializer(
            page,
            many=True,
            context={'request': request}
        )

        return paginator.get_paginated_response(serializer.data)


    def post(self, request):
        serializer = ProductSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(seller=request.user)
            return Response(serializer.data, status=201)

        return Response(serializer.errors, status=400)


class ProductDetailView(APIView):

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated, IsSeller]

        return [permission() for permission in permission_classes]


    def get_object(self, request, pk):
        if request.user.is_authenticated:
            products = Product.objects.filter(
                Q(is_active=True) |
                Q(seller=request.user)
            )
        else:
            products = Product.objects.filter(is_active=True)

        return get_object_or_404(products, pk=pk)


    def get(self, request, pk):
        product = self.get_object(request, pk)

        serializer = ProductSerializer(
            product,
            context={'request': request}
        )

        return Response(serializer.data)


    def put(self, request, pk):
        product = get_object_or_404(
            Product,
            pk=pk,
            seller=request.user
        )

        serializer = ProductSerializer(
            product,
            data=request.data
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=400)


    def patch(self, request, pk):
        product = get_object_or_404(
            Product,
            pk=pk,
            seller=request.user
        )

        serializer = ProductSerializer(
            product,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=400)


    def delete(self, request, pk):
        product = get_object_or_404(
            Product,
            pk=pk,
            seller=request.user
        )

        product.delete()

        return Response(status=204)



class CategoryListView(APIView):

    def get_permissions(self):
        if self.request.method == 'POST':
            permission_classes = [IsAdminUser]
        else:
            permission_classes = [AllowAny]

        return [permission() for permission in permission_classes]

    def get(self, request):
        categories = Category.objects.filter(parent__isnull=True)
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CategorySerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)

        return Response(serializer.errors, status=400)


class CategoryDetailView(APIView):

    permission_classes = [IsAdminUser]

    def get_object(self, pk):
        return get_object_or_404(Category, pk=pk)

    def get(self, request, pk):
        category = self.get_object(pk)
        serializer = CategorySerializer(category)
        return Response(serializer.data)

    def put(self, request, pk):
        category = self.get_object(pk)

        serializer = CategorySerializer(
            category,
            data=request.data
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=400)

    def patch(self, request, pk):
        category = self.get_object(pk)

        serializer = CategorySerializer(
            category,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        category = self.get_object(pk)
        category.delete()

        return Response(status=204)