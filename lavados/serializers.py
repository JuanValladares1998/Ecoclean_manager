from rest_framework import serializers
from .models import WashRecord, Notification, EmployeeProfile

class WashRecordSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)
    last_edited_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = WashRecord
        fields = [
            "id", "ot", "numero_placa", "marca", "modelo",
            "tipo_lavado", "tipo_vehiculo", "linea_negocio",
            "fecha",
            "created_by", "last_edited_by", "created_at", "updated_at",
            "editable_window_open",
        ]
        read_only_fields = ["created_by", "last_edited_by", "created_at", "updated_at", "editable_window_open"]

class NotificationSerializer(serializers.ModelSerializer):
    record_ot = serializers.CharField(source="record.ot", read_only=True)
    actor_username = serializers.CharField(source="actor.username", read_only=True)

    class Meta:
        model = Notification
        fields = ["id", "record", "record_ot", "actor", "actor_username", "message", "change_summary", "created_at", "read_at"]
        read_only_fields = ["actor", "message", "change_summary", "created_at", "read_at"]


class EmployeeProfileSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = EmployeeProfile
        fields = [
            "user", "dni", "fecha_ingreso", "estado_civil",
            "telefono", "direccion", "fecha_nacimiento", "activo",
            "created_at", "updated_at",
        ]
        read_only_fields = ["user", "created_at", "updated_at"]