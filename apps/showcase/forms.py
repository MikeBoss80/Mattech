"""
Forms for showcase authentication flows.
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _


class SecureAuthenticationForm(AuthenticationForm):
    """Authentication form with safer defaults and localized labels."""

    username = forms.EmailField(
        label=_('Correo electrónico'),
        widget=forms.EmailInput(
            attrs={
                'autofocus': True,
                'autocomplete': 'username',
                'placeholder': 'tu@negocio.com',
            }
        ),
    )
    password = forms.CharField(
        label=_('Contraseña'),
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'autocomplete': 'current-password',
                'placeholder': '••••••••',
            }
        ),
    )
