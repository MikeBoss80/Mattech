import secrets

from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Q, Manager
from django.conf import settings
from apps.core.models import BaseModel


class Lead(BaseModel):
    """
    Lead captured from either:
    - MatTech public site (scope=platform)
    - A tenant business site (scope=tenant)
    """

    class Scope(models.TextChoices):
        PLATFORM = 'platform', 'Platform (MATTECH)'
        TENANT = 'tenant', 'Tenant (Client)'

    class Status(models.TextChoices):
        NEW = 'new', 'New'
        CONTACTED = 'contacted', 'Contacted'
        QUALIFIED = 'qualified', 'Qualified'
        CLOSED = 'closed', 'Closed'
        LOST = 'lost', 'Lost'
        SPAM = 'spam', 'Spam'

    class Source(models.TextChoices):
        WEB_FORM = "web_form", "Web Form"
        LANDING = "landing_page", "Landing Page"
        API = "api", "API"
        IMPORT = "import", "Import"
        EMBED = "embed", "Embed"

    class LeadManager(Manager):
        """custom manager para lead
        proporciona métodos específicos para crearleads, como filtrado por estado o fuente.
        """

        def create_from_contact_form(self, form_data, request):
            """
            Crea un Lead desde datos validados del formulario de contacto.
            
            Args:
                form_data: dict con datos validados del formulario
                request: HttpRequest para capturar IP, User-Agent, URL, etc.
            
            Returns:
                Lead: instancia creada
            """
            ip_address = self._get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            page_url = request.build_absolute_uri()

            lead = self.create(
                scope=Lead.Scope.PLATFORM,
                business=None,
                name=form_data['name'],
                email=form_data['email'],
                phone=form_data.get('phone', ''),
                message=form_data.get('message', ''),
                source=Lead.Source.WEB_FORM,
                page_url=page_url,
                metadata={'business_type': form_data.get('business_type', '')},
                ip_address=ip_address,
                user_agent=user_agent,
                status=Lead.Status.NEW,
            )


            return lead

        @staticmethod
        def _get_client_ip(request):
            """Extrae la IP del cliente desde el request, considerando proxies."""
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip = x_forwarded_for.split(',')[0]
            else:
                ip = request.META.get('REMOTE_ADDR')
            return ip

    # Scope defines who owns the lead: MatTech platform or a tenant business.
    scope = models.CharField(max_length=20, choices=Scope.choices, db_index=True)

    business = models.ForeignKey(
        'business.Business',
        on_delete=models.CASCADE, 
        null=True,
        blank=True,
        related_name='leads'
    )

    name = models.CharField(max_length=255)
    email = models.EmailField(db_index=True)
    phone = models.CharField(max_length=30, blank=True)
    message = models.TextField(blank=True)

    # Source helps attribution (web form, landing, API, import).
    source = models.CharField(
        max_length=60,
        choices=Source.choices,
        default=Source.WEB_FORM,
    )

    page_url = models.URLField(blank=True)
    # Flexible context (UTM tags, campaign id, referrer, etc.).
    metadata = models.JSONField(default=dict, blank=True)

    # Useful for traffic analysis and basic abuse detection.
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )

    objects = LeadManager()

    class Meta:
        db_table = 'leads'
        indexes = [
            models.Index(fields=['scope', 'status']),
            models.Index(fields=['business', 'status']),
            models.Index(fields=['created_at']),
        ]
        constraints = [
            models.CheckConstraint(
                name='lead_scope_business_consistency',
                check=(
                    (Q(scope='platform') & Q(business__isnull=True)) |
                    (Q(scope='tenant') & Q(business__isnull=False))
                ),
            ),
        ]

    def clean(self):
        """Application-level validation that mirrors DB constraint rules."""
        if self.scope == self.Scope.TENANT and not self.business:
            raise ValidationError('Tenant lead requires a business association')
        if self.scope == self.Scope.PLATFORM and self.business_id is not None:
            raise ValidationError('Platform lead must not have business.')

    def __str__(self):
        target = self.business.name if self.business else "MatTech"
        return f"{self.name} -> {target}"


class LeadStatusHistory(BaseModel):
    """Audit trail for lead status transitions."""

    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name='status_history',
    )
    from_status = models.CharField(max_length=20, choices=Lead.Status.choices)
    to_status = models.CharField(max_length=20, choices=Lead.Status.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lead_status_changes',
    )

    class Meta:
        db_table = 'lead_status_history'
        indexes = [
            models.Index(fields=['lead', '-created_at']),
            models.Index(fields=['to_status']),
        ]

    def __str__(self):
        return f"{self.lead_id}: {self.from_status} -> {self.to_status}"


class LeadNote(BaseModel):
    """Internal team notes attached to a lead."""

    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name='notes',
    )
    note = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lead_notes',
    )

    class Meta:
        db_table = 'lead_notes'
        indexes = [
            models.Index(fields=['lead', '-created_at']),
        ]

    def __str__(self):
        return f"Note {self.uuid} for lead {self.lead_id}"


class PublicLeadCaptureEndpoint(BaseModel):
    """Public shareable endpoint for capturing leads per business."""

    business = models.OneToOneField(
        'business.Business',
        on_delete=models.CASCADE,
        related_name='public_lead_endpoint',
    )
    token = models.CharField(max_length=64, unique=True, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = 'public_lead_capture_endpoints'

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = self.generate_token()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_token() -> str:
        return secrets.token_urlsafe(24)

    def rotate_token(self):
        self.token = self.generate_token()
        self.save(update_fields=['token', 'updated_at'])

    def __str__(self):
        return f"Lead endpoint for {self.business.name}"