from django import forms
from .models import WashRecord, TipoLavado, TipoVehiculo, LineaNegocio

class WashRecordForm(forms.ModelForm):
    class Meta:
        model = WashRecord
        fields = ("ot","numero_placa","marca","modelo","tipo_lavado","tipo_vehiculo","linea_negocio","fecha")
        widgets = {
            "fecha": forms.DateInput(attrs={"type": "date"}),
        }
