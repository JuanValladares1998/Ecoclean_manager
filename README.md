# EcoClean Manager (Autowash)

Sistema en **Django** para registrar y auditar **lavados de autos** con control de permisos por rol, ventana de edición de 24 h, **notificaciones a supervisores** y **exportación mensual a Excel**.

---

## 🚀 Características

* **Roles**

  * **Administrador (superuser)**: acceso total; crea *supervisores* y *operarios* desde la web.
  * **Supervisor**: ve **todos** los lavados, recibe **alertas** de cambios, puede **exportar Excel** mensual.
  * **Operario**: ve y crea **solo sus** lavados.
* **Reglas de edición**

  * El operario puede **editar durante 24 h** desde la creación. Si edita, se genera **notificación** al supervisor.
  * Supervisor/Administrador **siempre** pueden editar.
* **Exportar a Excel** por **mes/año** con hoja de datos y hoja de **resumen** (por tipo de lavado, vehículo y línea de negocio).
* **Perfiles de empleados** (DNI, fecha de ingreso, estado civil, teléfono, dirección, nacimiento, activo).
* **UI con Django templates**, componentes reutilizables de formularios y filtros de plantilla para roles.
* **API (base)** disponible con DRF (opcional para futuras integraciones).

---

## 🧱 Stack

* Python 3.11+ (probado con 3.13)
* Django 5.2.x
* Django REST Framework
* django-filter
* openpyxl (exportación Excel)
* SQLite por defecto (puedes cambiar a Postgres/MySQL)

---

## 📦 Instalación

```bash
git clone https://github.com/<tu-org>/ecoclean_manager.git
cd ecoclean_manager

# 1) Entorno virtual
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 2) Dependencias
pip install -U pip
pip install django==5.2.7 djangorestframework django-filter openpyxl

# 3) Migraciones
python manage.py migrate

# 4) Crear superusuario (administrador)
python manage.py createsuperuser

# 5) Iniciar servidor
python manage.py runserver
```

> **URL por defecto**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## ⚙️ Configuración (opcional)

Variables comunes en `settings.py`:

* `TIME_ZONE = "America/Lima"`
* `USE_TZ = True`
* `ALLOWED_HOSTS = ["*"]` (ajústalo en producción)
* `STATIC_URL = "/static/"`

Si usas `.env`/producción, coloca tu `SECRET_KEY` y desactiva `DEBUG`.

---

## 👥 Roles & permisos

| Acción                      | Admin (superuser) | Supervisor | Operario                     |
| --------------------------- | ----------------- | ---------- | ---------------------------- |
| Ver todos los lavados       | ✅                 | ✅          | ❌ (solo propios)             |
| Crear lavados               | ✅                 | ✅          | ✅                            |
| Editar lavados              | ✅                 | ✅          | ✅ (solo propios y **≤24 h**) |
| Ver notificaciones          | ✅                 | ✅          | ❌                            |
| Exportar a Excel            | ✅                 | ✅          | ❌                            |
| Crear usuarios (con perfil) | ✅                 | ❌          | ❌                            |

**Grupos requeridos** (crear una vez, si no existen):

```bash
python manage.py shell
```

```py
from django.contrib.auth.models import Group
for name in ["supervisor", "operario"]:
    Group.objects.get_or_create(name=name)
print("Listo.")
```

> El **Administrador** es un `superuser` (no necesita grupo).
> Asignación de rol para usuarios nuevos: se hace al crearlos (grupo `supervisor` u `operario`).

---

## 🗂️ Modelos principales

* `WashRecord`: OT, número de placa, marca, modelo, **tipo de lavado** (básico/standard/premium), **tipo vehículo** (camioneta/auto/van), **línea de negocio** (gps/laminas/mantenimiento), **fecha**, `created_by`, `last_edited_by`, `created_at`, `updated_at` y propiedad `editable_window_open` (24 h).
* `Notification`: referencia al `WashRecord`, `actor`, `message`, `change_summary`, `read_at`, `created_at`.
* `EmployeeProfile`: `user`, `dni`, `fecha_ingreso`, `estado_civil`, `telefono`, `direccion`, `fecha_nacimiento`, `activo`.
* `EstadoCivil`: enum (`SOLTERO`, `CASADO`, …).

---

## 🧭 Rutas (principales)

* **Home / Dashboard**: `/`
* **Lavados**

  * Listado: `/lavados/`
  * Nuevo: `/lavados/nuevo/`
  * Editar: `/lavados/<id>/editar/`
* **Notificaciones (supervisor/admin)**

  * Listado: `/notificaciones/`
  * Marcar leído (POST): `/notificaciones/<id>/leer/`
* **Exportar Excel (supervisor/admin)**: `/exportar/?year=YYYY&month=M`

  > Sin parámetros muestra un formulario simple para elegir mes/año.
* **Usuarios**

  * Crear (solo admin): `/usuarios/nuevo/`
* **Perfil** (usuario actual)

  * Ver: `/perfil/`
  * Editar: `/perfil/editar/`
* **Auth**

  * Login: `/login/`
  * Logout (POST): `/logout/`

---

## 🧩 Plantillas & tags

* **Layout**: `templates/base.html`

  * Navbar contextual por rol, logout por **POST** y `includes/messages.html`.
* **Parciales**:

  * `templates/includes/messages.html` – mensajes de Django.
  * `templates/includes/form_fields.html` – render genérico de campos:

    ```django
    {% include "includes/form_fields.html" with form_section=form fields="campo1,campo2,..." %}
    ```
* **Tags de plantilla** (app `lavados.templatetags`):

  * `auth_extras`: `is_admin`, `is_supervisor`, `is_operario`.
  * `forms_extras`: `split`, `get_field` (para acceder a campos por nombre).

> **Importante**: en las vistas que usen filtros de rol en HTML, agrega `{% load auth_extras %}` (o hazlo en `base.html` y herédalo).

---

## 📤 Exportación a Excel

* Vista: `/exportar/`
* Parámetros: `year` y `month`
* Salida: archivo `lavados_YYYY_MM.xlsx` con:

  * **Hoja “Lavados”**: datos fila a fila.
  * **Hoja “Resumen”**: totales + agregados por tipo de lavado, vehículo y línea de negocio.
* Librería: `openpyxl`.

---

## 🔔 Notificaciones

* Se crean cuando un **operario** edita un lavado dentro de las 24 h.
* Vista para supervisores: `/notificaciones/` (filtro “No leídas”).
* “Marcar leído” por **POST** con CSRF.

---

## 👤 Creación de usuarios (solo admin)

Página: `/usuarios/nuevo/`
Se crea:

1. **Usuario** (username, nombre, email, contraseña, **rol=grupo**).
2. **Perfil** (DNI, fecha de ingreso, etc.).

---

## 🧪 Comandos útiles

```bash
# Crear grupos básicos
python manage.py shell -c "from django.contrib.auth.models import Group; [Group.objects.get_or_create(name=n) for n in ['supervisor','operario']]"

# Crear súper usuario
python manage.py createsuperuser

# Cargar el sitio
python manage.py runserver
```

---

## 🧰 Estructura (resumen)

```
autowash/
├─ autowash/
│  ├─ settings.py
│  └─ urls.py
├─ lavados/
│  ├─ models.py
│  ├─ forms.py
│  ├─ web_views.py
│  ├─ permissions.py
│  ├─ context_processors.py
│  ├─ templatetags/
│  │  ├─ auth_extras.py
│  │  └─ forms_extras.py
│  └─ admin.py
├─ templates/
│  ├─ base.html
│  ├─ includes/
│  │  ├─ messages.html
│  │  └─ form_fields.html
│  └─ lavados/
│     ├─ dashboard.html
│     ├─ list.html
│     ├─ form.html
│     ├─ notifications.html
│     ├─ export.html
│     ├─ user_create.html
│     ├─ profile_detail.html
│     └─ profile_form.html
└─ manage.py
```

---

## 🔐 Seguridad

* **Logout y acciones** que cambian estado: usar **POST** + `{% csrf_token %}`.
* Limitar `ALLOWED_HOSTS` en producción.
* Rotar `SECRET_KEY` y desactivar `DEBUG`.

---

## 🤝 Contribuir

1. Crea un branch a partir de `main`.
2. Añade/ajusta tests si aplica.
3. Abre un PR explicando el cambio y cómo probarlo.

---

## 📄 Licencia

MIT (o la que prefieras). Añade `LICENSE` al repo.

---

## 🆘 Soporte / FAQ

* **No veo “Exportar” o “Notificaciones”** → tu usuario debe estar en grupo **supervisor** o ser **superuser**.
* **404 en `/usuarios/nuevo/`** → asegúrate de tener la ruta en `urls.py` y estar logueado como superuser.
* **Error de template con `includes/form_fields.html`** → confirma que existe y que cargas `forms_extras`.

---

¿Quieres que agregue un **scripts de seed** (grupos y un usuario demo) o un **Dockerfile**? Puedo dejarte ambos listos.
