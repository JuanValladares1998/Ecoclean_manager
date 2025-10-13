from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from django.conf import settings  # Para referir al modelo de usuario configurado (AUTH_USER_MODEL)
from django.core.validators import RegexValidator
from django.db import models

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
        
class EstadoCivil(models.TextChoices):
    # Enumeración de estados civiles, así mantienes valores controlados
    SOLTERO = "SOLTERO", "Soltero/a"
    CASADO = "CASADO", "Casado/a"
    CONVIVIENTE = "CONVIVIENTE", "Conviviente"
    DIVORCIADO = "DIVORCIADO", "Divorciado/a"
    VIUDO = "VIUDO", "Viudo/a"

class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    # 👉 Permitimos null/blank para que el perfil pueda existir aunque no se haya llenado aún.
    dni = models.CharField(
        "DNI",
        max_length=12,
        unique=True,
        validators=[RegexValidator(r"^\d{8}$", "El DNI debe tener 8 dígitos.")],
        blank=True,    # <—
        null=True      # <—
    )

    # 👉 También relajamos estos dos, o les pondremos defaults al crear (ver pasos de abajo).
    fecha_ingreso = models.DateField("Fecha de ingreso", blank=True, null=True)  # <—
    estado_civil = models.CharField(max_length=12, choices=EstadoCivil.choices, blank=True, null=True)  # <—

    telefono = models.CharField(max_length=20, blank=True)
    direccion = models.CharField(max_length=200, blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    activo = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Perfil de empleado"
        verbose_name_plural = "Perfiles de empleados"

    def __str__(self):
        return f"{self.user.username} · DNI {self.dni or '—'}"