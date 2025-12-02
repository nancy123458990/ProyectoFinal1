from rest_framework import routers
from django.urls import path, include
from .views import (
    RegistroUsuarioViewSet, CategoriaViewSet, PromocionViewSet,
    HorarioDisponibleViewSet, ServicioViewSet, ComboViewSet,
    ComboServicioViewSet, ReservaViewSet, DetalleReservaViewSet,
    PagoViewSet, CancelacionViewSet
)

router = routers.DefaultRouter()
router.register(r'usuarios', RegistroUsuarioViewSet)
router.register(r'categorias', CategoriaViewSet)
router.register(r'promociones', PromocionViewSet)
router.register(r'horarios', HorarioDisponibleViewSet)
router.register(r'servicios', ServicioViewSet)
router.register(r'combos', ComboViewSet)
router.register(r'combo-servicios', ComboServicioViewSet)

# --- AQUÍ ESTÁ LA CORRECCIÓN ---
# Agregamos basename='...' para que funcione con las nuevas vistas seguras
router.register(r'reservas', ReservaViewSet, basename='reserva')
router.register(r'pagos', PagoViewSet, basename='pago')
router.register(r'cancelaciones', CancelacionViewSet, basename='cancelacion')
# -------------------------------

router.register(r'detalles-reserva', DetalleReservaViewSet)

urlpatterns = [
    path('', include(router.urls)),
]