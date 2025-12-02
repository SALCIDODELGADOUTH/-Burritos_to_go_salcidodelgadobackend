from rest_framework import viewsets
from .models import Usuario, Producto, Categoria, Pedido
from .serializers import * # Importa todos los serializadores
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from decimal import Decimal
from .models import Producto, Pedido
from .serializers import CrearPedidoSerializer


class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer

class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.filter(activo=True)
    serializer_class = ProductoSerializer

class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

class PedidoViewSet(viewsets.ModelViewSet):
    queryset = Pedido.objects.all()
    serializer_class = PedidoSerializer
    
    # Asigna el usuario actual como cliente al crear un pedido
    def perform_create(self, serializer):
        serializer.save(cliente=self.request.user)

class CrearPedidoView(APIView):
    # Requiere que el usuario esté autenticado para acceder
    permission_classes = [IsAuthenticated]

    def post(self, request):
        productos_ids = request.data.get('productos', [])
        # Filtra solo los productos existentes y activos
        productos = Producto.objects.filter(id__in=productos_ids, activo=True)

        if not productos.exists():
            return Response({'error': 'No se encontraron productos válidos.'}, status=400)

        # Calcula el total sumando los precios de los productos
        total = sum([p.precio for p in productos])
        cliente = request.user

        # Verifica el saldo del cliente
        if cliente.saldo < total:
            return Response({
                'error': 'Saldo insuficiente.',
                'saldo_actual': cliente.saldo,
                'total_pedido': total,
                'faltante': round(total - cliente.saldo, 2)
            }, status=400)

        # Crea el objeto Pedido y descuenta el saldo
        pedido = Pedido.objects.create(
            cliente=cliente,
            total=total,
            estatus='pendiente',
            fecha=timezone.now()
        )
        # Asocia los productos al pedido (relación ManyToMany)
        pedido.productos.set(productos)
        
        # Descuenta el saldo y guarda el cliente
        cliente.saldo -= total
        cliente.save()

        return Response({
            'mensaje': 'Pedido creado exitosamente.',
            'pedido_id': pedido.id,
            'total': total,
            'productos': [p.nombre for p in productos],
            'fecha': pedido.fecha,
            'saldo_restante': cliente.saldo
        })