from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


User = get_user_model()


class SignupForm(forms.Form):
    """Public signup form for MatTech showcase."""

    business_name = forms.CharField(max_length=255, required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=True)
    password2 = forms.CharField(widget=forms.PasswordInput, required=True)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Este correo ya esta registrado.")
        if User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError("Este correo ya esta registrado.")
        return email

    def clean_business_name(self):
        business_name = self.cleaned_data["business_name"].strip()
        if len(business_name) < 3:
            raise forms.ValidationError("El nombre del negocio debe tener al menos 3 caracteres.")
        return business_name

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password2 = cleaned_data.get("password2")

        if password and password2 and password != password2:
            self.add_error("password2", "Las contrasenas no coinciden.")

        if password:
            try:
                validate_password(password)
            except ValidationError as exc:
                self.add_error("password", exc)
            except Exception as exc:  # pragma: no cover - defensive fallback
                self.add_error("password", str(exc))

        return cleaned_data
