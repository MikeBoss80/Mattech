from django import forms


class ContactForm(forms.Form):
    """
    Formulario para capturar leads desde la página de contacto.

    Objetivo:
    - Recoger información básica del usuario
    - Validar datos antes de enviarlos a la BD
    - Asegurar que los leads tipo tenant tengan negocio
    """

    # =========================
    # CAMPOS DEL FORMULARIO
    # =========================

    name = forms.CharField(
        max_length=255,
        required=True,
        label="Nombre completo",
        widget=forms.TextInput(attrs={
            'placeholder': 'Ej: Laura Martínez',
            'class': 'form-input'
        })
    )

    email = forms.EmailField(
        required=True,
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            'placeholder': 'tu@negocio.com',
            'class': 'form-input'
        })
    )

    phone = forms.CharField(
        max_length=30,
        required=False,
        label="Teléfono",
        widget=forms.TextInput(attrs={
            'placeholder': '+57 300 000 0000',
            'class': 'form-input'
        })
    )

    business_type = forms.ChoiceField(
        required=False,
        label="Tipo de negocio",
        choices=[
            ('', 'Selecciona una opción'),
            ('barberia', 'Barbería'),
            ('restaurante', 'Restaurante'),
            ('pasteleria', 'Pastelería'),
            ('tienda', 'Tienda'),
            ('lavanderia', 'Lavandería'),
            ('otro', 'Otro'),
        ],
        widget=forms.Select(attrs={'class': 'form-input'})
    )

    message = forms.CharField(
        required=True,
        label="Mensaje",
        widget=forms.Textarea(attrs={
            'placeholder': 'Cuéntanos qué quieres construir con MatTech...',
            'rows': 6,
            'class': 'form-input'
        })
    )

    # =========================
    # VALIDACIONES POR CAMPO
    # =========================

    def clean_email(self):
        """
        Validación específica del campo email.

        Se ejecuta automáticamente cuando Django valida el formulario.
        Aquí puedes:
        - Normalizar el email
        - Bloquear dominios
        - Validar duplicados (si usas BD)
        """
        email = self.cleaned_data.get('email')

        # Normalizamos el email a minúsculas
        email = email.lower()

        # Ejemplo: bloquear correos temporales (puedes ampliar esto)
        if "tempmail" in email:
            raise forms.ValidationError("No se permiten correos temporales.")

        return email

    def clean_phone(self):
        """
        Validación del teléfono.

        Opcional:
        - Limpiar espacios
        - Validar formato básico
        """
        phone = self.cleaned_data.get('phone')

        if phone:
            phone = phone.strip()

            # Validación simple: evitar letras
            if not any(char.isdigit() for char in phone):
                raise forms.ValidationError("El teléfono debe contener números.")

        return phone

    # =========================
    # VALIDACIÓN GLOBAL
    # =========================

    def clean(self):
        """
        Validación global del formulario.

        Se usa cuando necesitas validar relaciones entre campos.
        Ejemplo clave aquí:
        - Si es un lead tipo negocio (tenant), debe tener business_type
        """
        cleaned_data = super().clean()

        business_type = cleaned_data.get('business_type')
        message = cleaned_data.get('message')

        # Regla de negocio:
        # Si el usuario escribe un mensaje "serio" pero no define negocio → error
        if message and not business_type:
            raise forms.ValidationError(
                "Debes seleccionar un tipo de negocio para continuar."
            )

        return cleaned_data


class PublicLeadCaptureForm(forms.Form):
    """Public lightweight form for tenant lead capture endpoint."""

    name = forms.CharField(max_length=255, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=30, required=False)
    message = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 4}))

    # Honeypot field for basic bot mitigation (must remain empty).
    website = forms.CharField(required=False)

    def clean_website(self):
        website = (self.cleaned_data.get('website') or '').strip()
        if website:
            raise forms.ValidationError('Solicitud no valida.')
        return ''