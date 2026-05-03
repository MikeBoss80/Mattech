from django.core.management.base import BaseCommand, CommandError

from apps.business.models import Business
from apps.users.models import User, UserBusinessRole


class Command(BaseCommand):
    help = (
        "Habilita catalogo para un negocio existente: agrega feature slug, "
        "asigna rol owner si falta y opcionalmente establece current_business en el usuario."
    )

    def add_arguments(self, parser):
        parser.add_argument("--business-slug", required=True, help="Slug del negocio")
        parser.add_argument("--username", required=False, help="Usuario para fijar current_business")

    def handle(self, *args, **options):
        business_slug = options["business_slug"]
        username = options.get("username")

        try:
            business = Business.objects.get(slug=business_slug)
        except Business.DoesNotExist as exc:
            raise CommandError(f"No existe negocio con slug '{business_slug}'.") from exc

        # 1) Feature flag del negocio
        features = business.features_enabled or []
        if "catalog" not in features:
            features.append("catalog")
            business.features_enabled = features
            business.save(update_fields=["features_enabled", "updated_at"])
            self.stdout.write(self.style.SUCCESS("Feature 'catalog' habilitado en el negocio."))
        else:
            self.stdout.write("Feature 'catalog' ya estaba habilitado.")

        # 2) Usuario objetivo
        target_user = None
        if username:
            try:
                target_user = User.objects.get(username=username)
            except User.DoesNotExist as exc:
                raise CommandError(f"No existe usuario '{username}'.") from exc
        elif business.owner_id:
            target_user = business.owner

        # 3) Rol en negocio
        if target_user:
            role, created = UserBusinessRole.objects.get_or_create(
                user=target_user,
                business=business,
                defaults={"role": UserBusinessRole.Role.OWNER, "is_active": True},
            )

            if not created:
                dirty = False
                if not role.is_active:
                    role.is_active = True
                    dirty = True
                if role.role == UserBusinessRole.Role.VIEWER:
                    role.role = UserBusinessRole.Role.ADMIN
                    dirty = True
                if dirty:
                    role.save(update_fields=["role", "is_active", "updated_at"])

            target_user.current_business = business
            target_user.save(update_fields=["current_business"])

            self.stdout.write(
                self.style.SUCCESS(
                    f"Usuario '{target_user.username}' asociado al negocio y current_business actualizado."
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    "No se encontro usuario objetivo. Usa --username para fijar current_business."
                )
            )

        self.stdout.write(self.style.SUCCESS("Catalogo habilitado correctamente."))
