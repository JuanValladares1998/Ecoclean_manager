from django.contrib import admin
from .models import WashRecord, Notification
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import EmployeeProfile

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

class EmployeeProfileInline(admin.StackedInline):
    """
    Muestra el perfil embebido dentro del admin de User.
    """
    model = EmployeeProfile
    can_delete = False
    fk_name = "user"
    extra = 0

class UserAdmin(BaseUserAdmin):
    """
    Extiende el UserAdmin original para incluir el inline del perfil y
    mostrar el DNI en la lista de usuarios.
    """
    inlines = (EmployeeProfileInline,)
    list_select_related = ("profile",)

    # Columna adicional en el listado
    def dni(self, obj):
        return getattr(obj.profile, "dni", "")
    dni.short_description = "DNI"

    # Agrega la columna al listado
    list_display = BaseUserAdmin.list_display + ("dni",)

# Reemplaza el admin default por el extendido
admin.site.unregister(User)
admin.site.register(User, UserAdmin)