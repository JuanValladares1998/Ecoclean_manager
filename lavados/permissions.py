from rest_framework.permissions import BasePermission
from django.contrib.auth.models import Group

def is_in_group(user, name: str) -> bool:
    return user.is_superuser or user.groups.filter(name=name).exists()

def is_supervisor(user) -> bool:
    return is_in_group(user, 'supervisor')

def is_operario(user) -> bool:
    return is_in_group(user, 'operario')

class CanViewRecord(BasePermission):
    """Supervisores ven todo; operarios solo lo propio."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    def has_object_permission(self, request, view, obj):
        if is_supervisor(request.user):
            return True
        return obj.created_by_id == request.user.id
    
class CanEditRecord(BasePermission):
    """Operario: solo su registro y dentro de 24h. Supervisor: siempre."""
    def has_object_permission(self, request, view, obj):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        if is_supervisor(request.user):
            return True
        return obj.created_by_id == request.user.id and obj.editable_window_open
    