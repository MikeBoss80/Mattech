from django.contrib import messages
from django.shortcuts import redirect
from django.views.generic import FormView
from django.http import HttpResponse
from django.template.loader import render_to_string

from apps.leads.forms import PublicLeadCaptureForm
from apps.leads.services import (
    InvalidLeadCaptureEndpointError,
    InactiveBusinessLeadCaptureError,
    create_tenant_lead_from_public_form,
    resolve_public_capture_endpoint,
)
from apps.core.rate_limiting import check_multi_rate_limits, get_client_ip


class PublicLeadCaptureView(FormView):
    """Public endpoint page to capture leads for a specific business."""

    template_name = 'leads/public_capture.html'
    form_class = PublicLeadCaptureForm

    def dispatch(self, request, *args, **kwargs):
        self.capture_endpoint = None
        token = kwargs.get('token', '')
        try:
            self.capture_endpoint = resolve_public_capture_endpoint(token)
        except InvalidLeadCaptureEndpointError:
            messages.error(request, 'El formulario no esta disponible o fue desactivado.')
            return redirect('showcase:home')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['business'] = self.capture_endpoint.business if self.capture_endpoint else None
        return context

    def post(self, request, *args, **kwargs):
        """
        Handle POST requests with rate limiting.
        
        Checks rate limits by IP and session before processing the form:
        - IP limit: 5 captures per hour
        - Session limit: 3 captures per hour
        
        Returns 429 Too Many Requests if limits exceeded.
        """
        # Get client IP
        ip_address = get_client_ip(request)
        session_id = request.session.session_key or 'unknown'
        
        # Check rate limits (both IP and session must pass)
        allowed, details, retry_after = check_multi_rate_limits({
            f"capture:ip:{ip_address}": (5, 3600),  # 5 per hour per IP
            f"capture:session:{session_id}": (3, 3600),  # 3 per hour per session
        })
        
        if not allowed:
            # Render 429 error template
            context = {
                'retry_after': retry_after,
                'minutes_remaining': (retry_after + 59) // 60,  # Round up to minutes
                'details': details,
            }
            html = render_to_string('leads/rate_limit_error.html', context, request=request)
            return HttpResponse(html, status=429)
        
        # Proceed with form processing
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        try:
            create_tenant_lead_from_public_form(
                endpoint=self.capture_endpoint,
                form_data=form.cleaned_data,
                request=self.request,
            )
        except InactiveBusinessLeadCaptureError as exc:
            messages.error(self.request, str(exc))
            return self.form_invalid(form)

        messages.success(self.request, 'Gracias. Tu solicitud fue enviada correctamente.')
        return redirect(self.request.path)
