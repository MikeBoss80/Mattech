from django.db import migrations


DEFAULT_THEME_SLUG = 'modern_business'


def seed_default_theme(apps, schema_editor):
    Theme = apps.get_model('themes', 'Theme')

    defaults = {
        'name': 'Modern Business',
        'description': 'Tema base predeterminado para nuevos negocios.',
        'thumbnail': 'themes/thumbnails/default.jpg',
        'template_directory': 'themes/modern_business/',
        'is_active': True,
        'is_premium': False,
        'price': 0,
    }

    theme, created = Theme.objects.get_or_create(
        slug=DEFAULT_THEME_SLUG,
        defaults=defaults,
    )

    if not created and not theme.is_active:
        theme.is_active = True
        theme.save(update_fields=['is_active'])


def noop_reverse(apps, schema_editor):
    """Keep seeded theme on reverse to avoid breaking existing businesses."""
    return


class Migration(migrations.Migration):

    dependencies = [
        ('themes', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_default_theme, noop_reverse),
    ]
