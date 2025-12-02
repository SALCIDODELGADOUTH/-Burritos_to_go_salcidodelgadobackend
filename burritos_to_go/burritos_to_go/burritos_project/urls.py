from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Ruta para el panel de administración de Django
    path('admin/', admin.site.urls), 
    
    # Todas las rutas que empiecen con 'api/' se incluyen desde 'core.urls'
    path('api/', include('core.urls')), 
]