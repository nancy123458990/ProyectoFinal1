from django.http import HttpResponse

def home(request):
    return HttpResponse("Bienvenido al sistema de eventos y fiestas 🎉")

from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import (
    RegistroUsuario, Promocion, Categoria, Servicio, Combo, ComboServicio,
    HorarioDisponible, Reserva, DetalleReserva, Pago, Cancelacion
)
from .serializers import (
    RegistroUsuarioSerializer, PromocionSerializer, CategoriaSerializer,
    ServicioSerializer, ComboDetailSerializer, HorarioDisponibleSerializer,
    ReservaSerializer, DetalleReservaSerializer, PagoSerializer, CancelacionSerializer,
    ComboServicioSerializer
)

# --- VISTA DE USUARIOS ---
class RegistroUsuarioViewSet(viewsets.ModelViewSet):
    queryset = RegistroUsuario.objects.all()
    serializer_class = RegistroUsuarioSerializer

    def get_permissions(self):
        if self.action == 'create':
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]


# --- VISTAS DE CATÁLOGO (Públicas para usuarios logueados) ---

class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

class PromocionViewSet(viewsets.ModelViewSet):
    queryset = Promocion.objects.all()
    serializer_class = PromocionSerializer

class HorarioDisponibleViewSet(viewsets.ModelViewSet):
    queryset = HorarioDisponible.objects.all()
    serializer_class = HorarioDisponibleSerializer

class ServicioViewSet(viewsets.ModelViewSet):
    queryset = Servicio.objects.select_related('categoria').all()
    serializer_class = ServicioSerializer

class ComboServicioViewSet(viewsets.ModelViewSet):
    queryset = ComboServicio.objects.select_related('combo', 'servicio').all()
    serializer_class = ComboServicioSerializer

class ComboViewSet(viewsets.ModelViewSet):
    queryset = Combo.objects.select_related('promocion').prefetch_related('servicios').all()
    serializer_class = ComboDetailSerializer

class DetalleReservaViewSet(viewsets.ModelViewSet):
    queryset = DetalleReserva.objects.select_related('reserva', 'combo', 'servicio').all()
    serializer_class = DetalleReservaSerializer


# --- VISTAS FILTRADAS (Seguridad activada) ---

class ReservaViewSet(viewsets.ModelViewSet):
    serializer_class = ReservaSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Reserva.objects.none()
        if user.is_staff:
            return Reserva.objects.select_related('cliente', 'horario').all()
        return Reserva.objects.select_related('cliente', 'horario').filter(cliente=user)


class PagoViewSet(viewsets.ModelViewSet):
    serializer_class = PagoSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Pago.objects.none()
        if user.is_staff:
            return Pago.objects.all()
        return Pago.objects.filter(reserva__cliente=user)


class CancelacionViewSet(viewsets.ModelViewSet):
    serializer_class = CancelacionSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Cancelacion.objects.none()
        if user.is_staff:
            return Cancelacion.objects.all()
        return Cancelacion.objects.filter(reserva__cliente=user)