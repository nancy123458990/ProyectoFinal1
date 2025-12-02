# eventos/fiesta/auth_views.py

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import authenticate
from rest_framework import exceptions

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    
    @classmethod
    def get_token(cls, user):
        # Esta función se llama cuando el login es exitoso para crear el token
        token = super().get_token(user)

        # Añadimos datos personalizados al token (opcional, va en el payload del JWT)
        token['nombre'] = user.nombre
        token['email'] = user.email
        # Añadimos el rol también al token por si acaso se necesita decodificar en el futuro
        token['is_staff'] = user.is_staff 

        return token

    def validate(self, attrs):
        # 'attrs' contiene el 'email' y 'password' que envía el frontend
        
        # Usamos el 'authenticate' de Django, que ahora funciona correctamente
        # gracias a que configuramos AUTH_USER_MODEL y el Manager personalizado
        user = authenticate(
            request=self.context.get('request'),
            email=attrs.get('email'),
            password=attrs.get('password')
        )

        if not user:
            # Si 'authenticate' devuelve None, el login falló
            raise exceptions.AuthenticationFailed('Email o contraseña incorrecta.')

        if not user.is_active:
            raise exceptions.AuthenticationFailed('Usuario inactivo.')

        # Si el login es exitoso, generamos los tokens (access y refresh)
        data = super().validate(attrs)

        # --- AQUÍ AGREGAMOS EL DATO DEL ROL A LA RESPUESTA JSON ---
        # Esto es lo que tu frontend leerá en 'response.data.user'
        data['user'] = {
            'id': user.id,
            'nombre': user.nombre,
            'apellido': user.apellido,
            'email': user.email,
            'is_staff': user.is_staff  # <--- ¡ESTO ES LO NUEVO! (True=Admin, False=Cliente)
        }
        
        return data

class MyTokenObtainPairView(TokenObtainPairView):
    """
    Vista de login personalizada que usa nuestro serializer.
    """
    serializer_class = MyTokenObtainPairSerializer