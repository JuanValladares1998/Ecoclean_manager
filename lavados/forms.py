from django import forms
from .models import WashRecord, EmployeeProfile, EmployeeProfile, EstadoCivil
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

class WashRecordForm(forms.ModelForm):
    class Meta:
        model = WashRecord
        fields = ("ot","numero_placa","marca","modelo","tipo_lavado","tipo_vehiculo","linea_negocio","fecha")
        widgets = {
            "fecha": forms.DateInput(attrs={"type": "date"}),
        }

class ProfileForm(forms.ModelForm):
    class Meta:
        model = EmployeeProfile
        fields = [
            "dni", "fecha_ingreso", "estado_civil",
            "telefono", "direccion", "fecha_nacimiento", "activo",
        ]
        widgets = {
            "fecha_ingreso": forms.DateInput(attrs={"type": "date"}),
            "fecha_nacimiento": forms.DateInput(attrs={"type": "date"}),
        }
        
class AdminUserWithProfileForm(UserCreationForm):
    # Campos de User
    email = forms.EmailField(required=False, label="Email")
    first_name = forms.CharField(required=False, label="Nombres")
    last_name  = forms.CharField(required=False, label="Apellidos")
    rol = forms.ChoiceField(
        choices=[("operario", "Operario"), ("supervisor", "Supervisor")],
        label="Rol",
        required=True,
    )

    # Campos de Perfil
    dni = forms.CharField(label="DNI", required=True)
    fecha_ingreso = forms.DateField(label="Fecha de ingreso", widget=forms.DateInput(attrs={"type": "date"}))
    estado_civil = forms.ChoiceField(label="Estado civil", choices=EstadoCivil.choices, required=True)
    telefono = forms.CharField(label="Teléfono", required=False)
    direccion = forms.CharField(label="Dirección", required=False)
    fecha_nacimiento = forms.DateField(label="Fecha de nacimiento", required=False, widget=forms.DateInput(attrs={"type":"date"}))
    activo = forms.BooleanField(label="Activo", required=False, initial=True)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = (
            "username","first_name","last_name","email","rol",
            "password1","password2",
            "dni","fecha_ingreso","estado_civil","telefono","direccion","fecha_nacimiento","activo",
        )

    def clean_dni(self):
        dni = self.cleaned_data["dni"]
        import re
        if not re.fullmatch(r"\d{8}", dni):
            raise forms.ValidationError("El DNI debe tener 8 dígitos.")
        if EmployeeProfile.objects.filter(dni=dni).exists():
            raise forms.ValidationError("Este DNI ya está registrado.")
        return dni