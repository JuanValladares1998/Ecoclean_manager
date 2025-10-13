from datetime import datetime
from calendar import monthrange
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import viewsets, mixins, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter, SearchFilter
from .models import EmployeeProfile
from .serializers import EmployeeProfileSerializer

from .models import WashRecord, Notification
from .serializers import WashRecordSerializer, NotificationSerializer
from .permissions import CanViewRecord, CanEditRecord, is_supervisor, is_operario

import openpyxl
from openpyxl.utils import get_column_letter

class WashRecordViewSet(viewsets.ModelViewSet):
    queryset = WashRecord.objects.all()
    serializer_class = WashRecordSerializer
    permission_classes = [IsAuthenticated & CanViewRecord & CanEditRecord]
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_fields = ["tipo_lavado", "tipo_vehiculo", "linea_negocio", "fecha"]
    ordering_fields = ["fecha", "created_at"]
    search_fields = ["ot", "numero_placa", "marca", "modelo"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        return qs if is_supervisor(user) else qs.filter(created_by=user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, last_edited_by=self.request.user)

    @transaction.atomic
    def perform_update(self, serializer):
        instance_before = WashRecord.objects.select_for_update().get(pk=self.get_object().pk)
        user = self.request.user

        # Regla de edición
        if is_operario(user) and (instance_before.created_by_id != user.id or not instance_before.editable_window_open):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Solo puedes editar tus lavados dentro de las 24 horas.")

        instance = serializer.save(last_edited_by=user)

        # Si un operario editó (dentro de 24h), generar alerta a supervisores
        if is_operario(user):
            changed = {}
            for field in ["ot", "numero_placa", "marca", "modelo", "tipo_lavado", "tipo_vehiculo", "linea_negocio", "fecha"]:
                old = getattr(instance_before, field)
                new = getattr(instance, field)
                if old != new:
                    changed[field] = [str(old), str(new)]

            if changed:
                Notification.objects.create(
                    record=instance,
                    actor=user,
                    message=f"Operario {user.username} editó el lavado OT {instance.ot}.",
                    change_summary=changed
                )

    @action(detail=False, methods=["get"], url_path="exportar-excel")
    def exportar_excel(self, request):
        """
        Exporta un Excel del mes indicado (year, month) con:
        - Hoja 'Lavados': todos los registros visibles para el usuario
        - Hoja 'Resumen': conteos por tipo_lavado, tipo_vehiculo y línea de negocio
        """
        try:
            year = int(request.query_params.get("year", timezone.now().year))
            month = int(request.query_params.get("month", timezone.now().month))
        except ValueError:
            return Response({"detail": "Parámetros year/month inválidos."}, status=status.HTTP_400_BAD_REQUEST)

        start = datetime(year, month, 1, tzinfo=timezone.get_current_timezone())
        end_day = monthrange(year, month)[1]
        end = datetime(year, month, end_day, 23, 59, 59, tzinfo=timezone.get_current_timezone())

        qs = self.get_queryset().filter(fecha__gte=start.date(), fecha__lte=end.date()).order_by("fecha", "ot")

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Lavados"

        headers = ["OT", "Número laca", "Marca", "Modelo", "Tipo lavado", "Tipo vehículo", "Línea de negocio", "Fecha", "Creado por", "Creado en", "Editado en"]
        ws.append(headers)

        for r in qs:
            ws.append([
                r.ot, r.numero_placa, r.marca, r.modelo,
                r.tipo_lavado, r.tipo_vehiculo, r.linea_negocio,
                r.fecha.strftime("%Y-%m-%d"),
                r.created_by.username,
                r.created_at.astimezone(timezone.get_current_timezone()).strftime("%Y-%m-%d %H:%M"),
                r.updated_at.astimezone(timezone.get_current_timezone()).strftime("%Y-%m-%d %H:%M"),
            ])

        # Auto ancho
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 18

        # Resumen
        ws2 = wb.create_sheet(title="Resumen")
        ws2.append(["Métrica", "Valor"])

        total = qs.count()
        ws2.append(["Total lavados", total])

        # Por tipo de lavado
        ws2.append(["", ""])
        ws2.append(["== Por Tipo de Lavado ==", ""])
        for t in qs.values_list("tipo_lavado", flat=True).distinct():
            ws2.append([t, qs.filter(tipo_lavado=t).count()])

        # Por tipo de vehículo
        ws2.append(["", ""])
        ws2.append(["== Por Tipo de Vehículo ==", ""])
        for t in qs.values_list("tipo_vehiculo", flat=True).distinct():
            ws2.append([t, qs.filter(tipo_vehiculo=t).count()])

        # Por línea de negocio
        ws2.append(["", ""])
        ws2.append(["== Por Línea de Negocio ==", ""])
        for t in qs.values_list("linea_negocio", flat=True).distinct():
            ws2.append([t, qs.filter(linea_negocio=t).count()])

        # Respuesta
        filename = f"lavados_{year}_{month:02d}.xlsx"
        resp = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        resp["Content-Disposition"] = f'attachment; filename="{filename}"'
        wb.save(resp)
        return resp

class NotificationViewSet(mixins.ListModelMixin,
                          mixins.UpdateModelMixin,
                          viewsets.GenericViewSet):
    """
    Supervisores ven las notificaciones; se pueden marcar como leídas (PATCH con { "read": true }).
    """
    queryset = Notification.objects.select_related("record", "actor").all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Solo supervisores pueden ver alertas
        if not is_supervisor(self.request.user):
            return Notification.objects.none()
        return super().get_queryset().order_by("-created_at")

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        if not is_supervisor(request.user):
            return Response({"detail": "Solo supervisores pueden marcar como leídas."}, status=status.HTTP_403_FORBIDDEN)
        if request.data.get("read") in (True, "true", "True", 1, "1"):
            instance.mark_read()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

class MyProfileViewSet(mixins.RetrieveModelMixin,
                       mixins.UpdateModelMixin,
                       viewsets.GenericViewSet):
    """
    /api/mi-perfil/ → GET devuelve tu perfil
    /api/mi-perfil/ → PATCH actualiza tu perfil
    """
    serializer_class = EmployeeProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, _ = EmployeeProfile.objects.get_or_create(user=self.request.user)
        return profile