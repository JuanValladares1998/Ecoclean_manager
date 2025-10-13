from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('lavados.urls')),
    path('', include('lavados.web_urls')),
    path('', include('django.contrib.auth.urls'))
]
