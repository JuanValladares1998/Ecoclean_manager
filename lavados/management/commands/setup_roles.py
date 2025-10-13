# lavados/management/commands/setup_roles.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, User

class Command(BaseCommand):
    help = "Crea grupos operario y supervisor"

    def handle(self, *args, **kwargs):
        g1, _ = Group.objects.get_or_create(name="operario")
        g2, _ = Group.objects.get_or_create(name="supervisor")
        self.stdout.write(self.style.SUCCESS("Grupos creados/verificados."))

        # ejemplo: asignar manualmente desde admin o shell:
        # u = User.objects.get(username="juan")
        # u.groups.add(g1)
