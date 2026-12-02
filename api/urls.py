from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, CategoriaViewSet
from .health import health_check

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'categorias', CategoriaViewSet, basename='categoria')

urlpatterns = [
    path('health/', health_check, name='health'),
    path('', include(router.urls)),
]