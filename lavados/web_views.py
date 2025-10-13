from datetime import datetime
from calendar import monthrange
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, View
from django.db import transaction

from .models import WashRecord, Notification
from .forms import WashRecordForm

# Helpers de rol
def is_in(user, name): return user.is_authenticated and (user.is_superuser or user.groups.filter(name=name).exists())
def is_supervisor(user): return is_in(user, "supervisor")
def is_operario(user): return is_in(user, "operario")

# ───────────────── Dashboard
class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "lavados/dashboard.html"
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = WashRecord.objects.all() if is_supervisor(self.request.user) else WashRecord.objects.filter(created_by=self.request.user)
        today = timezone.localdate()
        ctx["total_mes"] = qs.filter(fecha__year=today.year, fecha__month=today.month).count()
        ctx["total_hoy"] = qs.filter(fecha=today).count()
        ctx["ultimos"] = qs.order_by("-created_at")[:8]
        return ctx

# ───────────────── Listado
class WashListView(LoginRequiredMixin, ListView):
    template_name = "lavados/list.html"
    context_object_name = "items"
    paginate_by = 20

    def get_queryset(self):
        qs = WashRecord.objects.all() if is_supervisor(self.request.user) else WashRecord.objects.filter(created_by=self.request.user)
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(ot__icontains=q) | qs.filter(numero_placa__icontains=q) | qs.filter(marca__icontains=q) | qs.filter(modelo__icontains=q)
        order = self.request.GET.get("order") or "-fecha"
        return qs.order_by(order)

# ───────────────── Crear
class WashCreateView(LoginRequiredMixin, CreateView):
    model = WashRecord
    form_class = WashRecordForm
    template_name = "lavados/form.html"
    success_url = reverse_lazy("lavado_list")

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.created_by = self.request.user
        obj.last_edited_by = self.request.user
        obj.save()
        messages.success(self.request, f"Lavado OT {obj.ot} registrado.")
        return super().form_valid(form)

# ───────────────── Editar (regla 24 h)
class WashUpdateView(LoginRequiredMixin, UpdateView):
    model = WashRecord
    form_class = WashRecordForm
    template_name = "lavados/form.html"
    success_url = reverse_lazy("lavado_list")

    @transaction.atomic
    def form_valid(self, form):
        obj_before = WashRecord.objects.select_for_update().get(pk=self.get_object().pk)
        user = self.request.user

        # Enforzar permisos: supervisor siempre; operario solo propio + 24h
        if is_operario(user):
            if obj_before.created_by_id != user.id or not obj_before.editable_window_open:
                messages.error(self.request, "Solo puedes editar tus lavados dentro de las 24 horas.")
                return HttpResponseForbidden("No permitido")

        obj = form.save(commit=False)
        obj.last_edited_by = user
        obj.save()

        # Notificación a supervisores si operario cambia algo
        if is_operario(user):
            changed = {}
            for f in ["ot","numero_placa","marca","modelo","tipo_lavado","tipo_vehiculo","linea_negocio","fecha"]:
                old, new = getattr(obj_before, f), getattr(obj, f)
                if old != new:
                    changed[f] = [str(old), str(new)]
            if changed:
                Notification.objects.create(
                    record=obj,
                    actor=user,
                    message=f"Operario {user.username} editó el lavado OT {obj.ot}.",
                    change_summary=changed,
                )
        messages.success(self.request, f"Lavado OT {obj.ot} actualizado.")
        return super().form_valid(form)

# ───────────────── Notificaciones (solo supervisor)
class NotificationListView(LoginRequiredMixin, ListView):
    template_name = "lavados/notifications.html"
    context_object_name = "notifs"
    paginate_by = 30
    def dispatch(self, request, *args, **kwargs):
        if not is_supervisor(request.user):
            return HttpResponseForbidden("Solo supervisores.")
        return super().dispatch(request, *args, **kwargs)
    def get_queryset(self):
        qs = Notification.objects.select_related("record","actor").order_by("-created_at")
        state = self.request.GET.get("state")
        if state == "unread":
            qs = qs.filter(read_at__isnull=True)
        return qs

class NotificationMarkReadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        if not is_supervisor(request.user):
            return HttpResponseForbidden("Solo supervisores.")
        try:
            notif = Notification.objects.get(pk=pk)
            notif.mark_read()
            messages.info(request, "Notificación marcada como leída.")
        except Notification.DoesNotExist:
            messages.error(request, "Notificación no encontrada.")
        return redirect("notifications")

# ───────────────── Exportar Excel (mes/año)
class ExportExcelView(LoginRequiredMixin, View):
    def get(self, request):
        # renderiza formulario simple o descarga si hay params
        year = request.GET.get("year")
        month = request.GET.get("month")
        if not year or not month:
            return TemplateView.as_view(template_name="lavados/export.html")(request)

        try:
            year = int(year); month = int(month)
        except ValueError:
            messages.error(request, "Parámetros inválidos.")
            return TemplateView.as_view(template_name="lavados/export.html")(request)

        start = datetime(year, month, 1, tzinfo=timezone.get_current_timezone())
        end = datetime(year, month, monthrange(year, month)[1], 23, 59, 59, tzinfo=timezone.get_current_timezone())

        qs = WashRecord.objects.all() if is_supervisor(request.user) else WashRecord.objects.filter(created_by=request.user)
        qs = qs.filter(fecha__gte=start.date(), fecha__lte=end.date()).order_by("fecha","ot")

        # Construir Excel (reutilizamos lógica del API)
        import openpyxl
        from openpyxl.utils import get_column_letter

        wb = openpyxl.Workbook()
        ws = wb.active; ws.title = "Lavados"
        headers = ["OT", "Número laca", "Marca", "Modelo", "Tipo lavado", "Tipo vehículo", "Línea de negocio", "Fecha", "Creado por", "Creado en", "Editado en"]
        ws.append(headers)
        for r in qs:
            ws.append([
                r.ot, r.numero_placa, r.marca, r.modelo,
                r.tipo_lavado, r.tipo_vehiculo, r.linea_negocio,
                r.fecha.strftime("%Y-%m-%d"),
                r.created_by.username,
                timezone.localtime(r.created_at).strftime("%Y-%m-%d %H:%M"),
                timezone.localtime(r.updated_at).strftime("%Y-%m-%d %H:%M"),
            ])
        for i in range(1, len(headers)+1):
            ws.column_dimensions[get_column_letter(i)].width = 18

        ws2 = wb.create_sheet("Resumen")
        def block(title, values):
            ws2.append(["", ""]); ws2.append([title, ""]); 
            for key, val in values:
                ws2.append([key, val])

        total = qs.count()
        ws2.append(["Métrica","Valor"]); ws2.append(["Total lavados", total])

        block("== Por Tipo de Lavado ==", qs.values_list("tipo_lavado", flat=True).distinct().order_by().values_list())
        block("== Por Tipo de Vehículo ==", qs.values_list("tipo_vehiculo", flat=True).distinct().order_by().values_list())
        block("== Por Línea de Negocio ==", qs.values_list("linea_negocio", flat=True).distinct().order_by().values_list())

        # Conteos reales (sobrescribimos placeholders)
        from collections import Counter
        def counts(field):
            return Counter(qs.values_list(field, flat=True))
        ws2.append(["", ""])
        ws2.append(["== Totales ==", ""])
        for title, counter in [
            ("Tipo lavado", counts("tipo_lavado")),
            ("Tipo vehículo", counts("tipo_vehiculo")),
            ("Línea negocio", counts("linea_negocio")),
        ]:
            ws2.append([title, ""])
            for k, v in counter.items(): ws2.append([k, v])

        resp = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        resp["Content-Disposition"] = f'attachment; filename="lavados_{year}_{month:02d}.xlsx"'
        wb.save(resp)
        return resp
