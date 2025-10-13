# lavados/templatetags/roles.py
from django import template
from django.contrib.auth.models import Group

register = template.Library()

def _in_group(user, name): 
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name=name).exists())

@register.filter
def is_supervisor(user): return _in_group(user, "supervisor")

@register.filter
def is_operario(user): return _in_group(user, "operario")
