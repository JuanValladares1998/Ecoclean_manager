from django.contrib import admin
from .models import WashRecord, Notification

@admin.register(WashRecord)
class WashRecordAdmin(admin.ModelAdmin):
    list_display = ("ot", "numero_placa", "tipo_lavado", "tipo_vehiculo", "linea_negocio", "fecha", "created_by", "created_at", "updated_at")
    list_filter = ("tipo_lavado", "tipo_vehiculo", "linea_negocio", "fecha")
    search_fields = ("ot", "numero_placa", "marca", "modelo", "created_by__username")

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("record", "actor", "created_at", "read_at")
    list_filter = ("created_at", "read_at")
    search_fields = ("record__ot", "actor__username", "message")
