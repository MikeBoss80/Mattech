"""Domain services for tenant/public lead capture flows."""

from urllib.parse import urlparse

from django.core.exceptions import ValidationError

from apps.business.models import Business
from apps.leads.models import Lead, PublicLeadCaptureEndpoint


class LeadCaptureError(Exception):
    """Base error for lead capture service operations."""


class InvalidLeadCaptureEndpointError(LeadCaptureError):
    """Raised when a public capture endpoint token is invalid or inactive."""


class InactiveBusinessLeadCaptureError(LeadCaptureError):
    """Raised when business is not active for lead capture."""


def get_or_create_public_capture_endpoint(business: Business) -> PublicLeadCaptureEndpoint:
    endpoint, _ = PublicLeadCaptureEndpoint.objects.get_or_create(business=business)
    if not endpoint.token:
        endpoint.token = PublicLeadCaptureEndpoint.generate_token()
        endpoint.save(update_fields=['token', 'updated_at'])
    return endpoint


def resolve_public_capture_endpoint(token: str) -> PublicLeadCaptureEndpoint:
    endpoint = PublicLeadCaptureEndpoint.objects.select_related('business').filter(
        token=token,
        is_active=True,
        business__is_active=True,
    ).first()
    if endpoint is None:
        raise InvalidLeadCaptureEndpointError('Endpoint no valido o inactivo.')
    return endpoint


def create_tenant_lead_from_public_form(*, endpoint: PublicLeadCaptureEndpoint, form_data: dict, request) -> Lead:
    business = endpoint.business
    if not business.is_active or business.is_suspended:
        raise InactiveBusinessLeadCaptureError('Este establecimiento no esta recibiendo leads en este momento.')

    ip_address = _get_client_ip(request)
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    page_url = request.build_absolute_uri()

    metadata = {
        'capture_token': endpoint.token,
        'referrer': request.META.get('HTTP_REFERER', ''),
        'utm_source': request.GET.get('utm_source', ''),
        'utm_medium': request.GET.get('utm_medium', ''),
        'utm_campaign': request.GET.get('utm_campaign', ''),
        'origin_domain': _safe_domain_from_url(request.META.get('HTTP_REFERER', '')),
    }

    lead = Lead.objects.create(
        scope=Lead.Scope.TENANT,
        business=business,
        name=form_data['name'],
        email=form_data['email'],
        phone=form_data.get('phone', ''),
        message=form_data.get('message', ''),
        source=Lead.Source.EMBED,
        page_url=page_url,
        metadata=metadata,
        ip_address=ip_address,
        user_agent=user_agent,
        status=Lead.Status.NEW,
    )
    return lead


def _get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')


def _safe_domain_from_url(url: str) -> str:
    if not url:
        return ''
    try:
        return urlparse(url).netloc
    except (ValueError, ValidationError):
        return ''
