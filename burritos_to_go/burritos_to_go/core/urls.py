from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProductoViewSet,
    CategoriaViewSet,
    PedidoViewSet,
    UsuarioViewSet,
    CrearPedidoView
)

# 1. Crear el Router
# El DefaultRouter gestiona automáticamente las URLs para los ViewSets (CRUD)
router = DefaultRouter()
router.register(r'productos', ProductoViewSet)
router.register(r'categorias', CategoriaViewSet)
router.register(r'pedidos', PedidoViewSet)
router.register(r'usuarios', UsuarioViewSet)

# 2. Definir los patrones de URLs
urlpatterns = [
    # Incluye todas las rutas generadas por el router (e.g., /productos/, /productos/1/, etc.)
    path('', include(router.urls)), 
    
    # Define la ruta específica para la vista de creación de pedidos (APIView)
    path('crear_pedido/', CrearPedidoView.as_view(), name='crear_pedido'),
]