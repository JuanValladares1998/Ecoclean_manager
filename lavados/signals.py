from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from .models import EmployeeProfile, EstadoCivil

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile_on_user_create(sender, instance, created, **kwargs):
    if created:
        EmployeeProfile.objects.get_or_create(
            user=instance,
            defaults={
                "fecha_ingreso": timezone.localdate(),   # hoy por defecto
                "estado_civil":  EstadoCivil.SOLTERO,    # default razonable
                # "dni": None  # se completa luego
            }
        )
