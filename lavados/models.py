from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class TipoLavado(models.TextChoices):
    BASICO = 'BASICO', 'Básico'
    ESTANDAR = 'ESTANDAR', 'Estándar'
    PREMIUM = 'PREMIUM', 'Premium'
    
class TipoVehiculo(models.TextChoices):
    AUTO = 'AUTO', 'Auto'
    CAMIONETA = 'CAMIONETA', 'Camioneta'
    VAN = 'VAN', 'Van'
    
class LineaNegocio(models.TextChoices):
    GPS = 'GPS', 'GPS'
    LAMINAS = 'LAMINAS', 'Láminas'
    MANTENIMIENTO = 'MANTENIMIENTO', 'Mantenimiento'
    
class WashRecord(models.Model):
    ot = models.CharField('OT', max_length=6, db_index=True)
    numero_placa = models.CharField('Número de placa', max_length=7)
    marca = models.CharField(max_length=20)
    modelo = models.CharField(max_length=20)
    tipo_lavado = models.CharField(max_length=10, choices=TipoLavado.choices)
    tipo_vehiculo = models.CharField(max_length=15, choices=TipoVehiculo.choices)
    linea_negocio = models.CharField(max_length=20, choices=LineaNegocio.choices)
    fecha = models.DateField(help_text='Fecha lavado')
    
    created_by = models.ForeignKey(User, on_delete=models.PROTECT,
                                   related_name='lavados_creados')
    last_edited_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                       blank=True, related_name='lavados_editados')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-fecha', '-created_at']
        indexes = [
            models.Index(fields=['fecha', 'linea_negocio']),
        ]
    
    def __str__(self):
        return f'OT {self.ot} - {self.numero_placa} - {self.tipo_lavado}'
    
    @property
    def editable_window_open(self) -> bool:
        """Operario puede editar hasta 24h desde la creación."""
        return timezone.now() <= self.created_at + timedelta(hours=24)
    
class Notification(models.Model):
    """Alerta para supervisores cuando un operario edita un registro dentro de las 24h."""
    record = models.ForeignKey(WashRecord, on_delete=models.CASCADE, related_name='notificaciones')
    actor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='acciones_generaron_alerta')
    message = models.TextField()
    change_summary = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    def mark_read(self):
        self.read_at = timezone.now()
        self.save(update_fields=['read_at'])