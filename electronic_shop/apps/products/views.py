from rest_framework import viewsets
from django.db.models import F
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer


class CategoryViewSet(viewsets.ModelViewSet):

    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ProductViewSet(viewsets.ModelViewSet):

    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    # Low Stock API
    @action(detail=False, methods=['get'])
    def low_stock(self, request):

        products = Product.objects.filter(
            stock__lte=F('min_stock')
        )

        serializer = self.get_serializer(products, many=True)

        return Response(serializer.data)