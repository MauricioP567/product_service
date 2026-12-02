from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Product, Categoria
from .serializers import ProductSerializer, CategoriaSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('categoria').all()
    serializer_class = ProductSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'categoria__nombre']
    ordering_fields = ['precio', 'stock', 'creado_en']
    ordering = ['-creado_en']

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """Productos con stock menor a 10."""
        productos = self.get_queryset().filter(stock__lt=10)
        serializer = self.get_serializer(productos, many=True)
        return Response(serializer.data)


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer