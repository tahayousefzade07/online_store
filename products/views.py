from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from users.permissions import IsSeller

from .models import Product
from .serializers import ProductSerializer


class ProductListCreateView(APIView):

    def get_permissions(self):
        if self.request.method == 'POST':
            permission_classes = [IsAuthenticated, IsSeller]
        else:
            permission_classes = [AllowAny]

        return [permission() for permission in permission_classes]


    def get(self, request):
        products = Product.objects.filter(is_active=True)

        serializer = ProductSerializer(
            products,
            many=True,
            context={'request': request}
        )

        return Response(serializer.data)


    def post(self, request):
        serializer = ProductSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(seller=request.user)
            return Response(serializer.data, status=201)

        return Response(serializer.errors, status=400)


class ProductDetailView(APIView):

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            permission_classes = [IsAuthenticated, IsSeller]
        else:
            permission_classes = [AllowAny]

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
