"""
URL configuration for eventos project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from fiesta.views import home

# --- 1. IMPORTS AÑADIDOS PARA EL LOGIN ---
from rest_framework_simplejwt.views import TokenRefreshView
# Importamos la vista personalizada que creamos en auth_views.py
from fiesta.auth_views import MyTokenObtainPairView
# --- FIN DE IMPORTS ---


urlpatterns = [
    path('admin/', admin.site.urls),
    
    # --- 2. RUTAS DE AUTENTICACIÓN JWT AÑADIDAS ---
    
    # Esta es la ruta para iniciar sesión (POST)
    # Devuelve el token de acceso, refresh y los datos del usuario (incluyendo is_staff)
    path('api/token/', MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    
    # Esta es la ruta para refrescar un token (POST)
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # --- 3. RUTAS DE TU API (ahora protegidas) ---
    # Apunta al archivo fiesta/urls.py donde definimos los routers
    path('api/', include('fiesta.urls')), 
    
    path('', home, name='home'), 
]