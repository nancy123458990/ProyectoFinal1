from rest_framework import serializers
from django.db import IntegrityError
# El import de 'make_password' ya no es necesario, el manager se encarga.
from .models import (
    RegistroUsuario, Promocion, Categoria, Servicio, Combo, ComboServicio,
    HorarioDisponible, Reserva, DetalleReserva, Pago, Cancelacion
)

# --- SERIALIZER DE USUARIO ACTUALIZADO ---
class RegistroUsuarioSerializer(serializers.ModelSerializer):
    """
    Serializer para el modelo RegistroUsuario.
    Maneja la creación y actualización de usuarios hasheando la contraseña.
    """
    
    # Este campo 'contrasena' es temporal. Lo recibe del frontend.
    # Es 'write_only' para que nunca se devuelva en una respuesta JSON.
    contrasena = serializers.CharField(write_only=True, required=False, style={'input_type': 'password'})

    class Meta:
        model = RegistroUsuario
        # Lista explícita de campos que SÍ se enviarán al frontend
        # --- AQUI AGREGAMOS 'is_staff' ---
        fields = ['id', 'nombre', 'apellido', 'telefono', 'email', 'fecha_registro', 'activo', 'contrasena', 'is_staff']
        read_only_fields = ['fecha_registro']
        
        # Ocultamos el campo 'password' real del modelo
        extra_kwargs = {
            'password': {'write_only': True, 'required': False}
        }

    def create(self, validated_data):
        # Usamos el manager 'create_user' que definimos en models.py
        # Él se encarga de hashear la contraseña.
        
        # Movemos 'contrasena' del frontend al argumento 'password' 
        # que espera create_user
        password = validated_data.pop('contrasena', None)
        
        if password is None:
             raise serializers.ValidationError({"contrasena": "La contraseña es obligatoria."})

        # Creamos el usuario usando el manager
        user = RegistroUsuario.objects.create_user(password=password, **validated_data)
        return user

    def update(self, instance, validated_data):
        # Si el usuario está actualizando su contraseña...
        if 'contrasena' in validated_data:
            password = validated_data.pop('contrasena')
            instance.set_password(password) # Usamos set_password para hashear

        # Actualiza el resto de los campos
        return super().update(instance, validated_data)


# --- RESTO DE SERIALIZERS ACTUALIZADOS (campos explícitos por seguridad) ---

class PromocionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promocion
        fields = [
            'id', 'nombre', 'descripcion', 'descuento_porcentaje', 
            'descuento_monto', 'fecha_inicio', 'fecha_fin', 'activo'
        ]


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre', 'descripcion', 'activo']


class HorarioDisponibleSerializer(serializers.ModelSerializer):
    class Meta:
        model = HorarioDisponible
        fields = [
            'id', 'fecha', 'hora_inicio', 'hora_fin', 
            'disponible', 'capacidad_reserva'
        ]


class PagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pago
        fields = [
            'id', 'reserva', 'metodo_pago', 'monto', 'estado_pago', 
            'fecha_pago', 'comprobante', 'notas'
        ]
        read_only_fields = ['fecha_pago']


class CancelacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cancelacion
        fields = [
            'id', 'reserva', 'motivo', 'fecha_cancelacion', 
            'monto_personalizado', 'reembolso_aplicado', 'fecha_reembolso'
        ]
        read_only_fields = ['fecha_cancelacion']


class ComboServicioSerializer(serializers.ModelSerializer):
    servicio_nombre = serializers.CharField(source='servicio.nombre', read_only=True)

    class Meta:
        model = ComboServicio
        fields = ['combo', 'servicio', 'servicio_nombre', 'cantidad']


class DetalleReservaSerializer(serializers.ModelSerializer):
    class Meta:
        model = DetalleReserva
        fields = (
            'id',
            'reserva',
            'combo',
            'servicio',
            'tipo',
            'cantidad',
            'precio_unitario',
            'subtotal'
        )


class ServicioSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = Servicio
        fields = [
            'id', 'categoria', 'categoria_nombre', 'nombre', 'descripcion', 
            'precio_base', 'duracion_horas', 'capacidad_persona', 
            'imagen', 'disponible', 'fecha_creacion'
        ]
        read_only_fields = ['fecha_creacion', 'categoria_nombre']


class ComboDetailSerializer(serializers.ModelSerializer):
    servicios_incluidos = ComboServicioSerializer(source='comboservicio_set', many=True, read_only=True)
    promocion_nombre = serializers.CharField(source='promocion.nombre', read_only=True)

    class Meta:
        model = Combo
        fields = [
            'id', 'nombre', 'descripcion', 'precio_combo', 'descuento_porcentaje',
            'imagen', 'activo', 'fecha_creacion', 'servicios', 'promocion',
            'servicios_incluidos', 'promocion_nombre'
        ]
        read_only_fields = ['fecha_creacion', 'promocion_nombre', 'servicios_incluidos']


class ReservaSerializer(serializers.ModelSerializer):
    detalles = DetalleReservaSerializer(many=True, required=False)
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    # Añadimos campos de horario para visualización
    fecha_horario = serializers.DateField(source='horario.fecha', read_only=True)
    hora_inicio_horario = serializers.TimeField(source='horario.hora_inicio', read_only=True)

    class Meta:
        model = Reserva
        fields = [
            'id', 'cliente', 'horario', 'codigo_reserva', 'fecha_evento',
            'fecha_inicio', 'direccion_evento', 'notas_especiales', 'subtotal',
            'descuento', 'impuestos', 'total', 'estado', 'fecha_reserva',
            'fecha_confirmacion', 'detalles', 'cliente_nombre', 
            'fecha_horario', 'hora_inicio_horario'
        ]
        read_only_fields = [
            'fecha_reserva',
            'cliente_nombre',
            'fecha_horario',
            'hora_inicio_horario'
        ]

    def validate_codigo_reserva(self, value):
        if not value:
            raise serializers.ValidationError("El código de reserva no puede estar vacío.")
        # Validación de unicidad (aunque el modelo ya la tiene, es buena práctica)
        if self.instance is None and Reserva.objects.filter(codigo_reserva=value).exists():
            raise serializers.ValidationError("Este código de reserva ya existe.")
        return value

    def create(self, validated_data):
        detalles_data = validated_data.pop('detalles', [])

        try:
            reserva = Reserva.objects.create(**validated_data)
        except IntegrityError as e:
            if 'codigo_reserva' in str(e):
                raise serializers.ValidationError({"codigo_reserva": "Este código de reserva ya existe."})
            raise

        for detalle_data in detalles_data:
            DetalleReserva.objects.create(reserva=reserva, **detalle_data)

        return reserva