"""
Showcase views - MatTech's own website

Public-facing views for the showcase site. These views handle the presentation
layer only; domain logic is delegated to appropriate services.
"""
import logging

from django.views.generic import FormView, TemplateView
from django.contrib.auth.views import LoginView as AuthLoginView, LogoutView as AuthLogoutView
from django.contrib.auth import login
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.cache import cache
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from apps.leads.forms import ContactForm
from apps.leads.models import Lead
from apps.users.forms import SignupForm
from .forms import SecureAuthenticationForm
from apps.users.services import (
    register_business_owner,
    OnboardingError,
    NoActiveThemeError,
)


logger = logging.getLogger('apps.auth')


def _get_client_ip(request):
    forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded_for:
        return forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')




class HomeView(TemplateView):
    template_name = 'showcase/home.html'


class PricingView(TemplateView):
    template_name = 'showcase/pricing.html'


class ExamplesView(TemplateView):
    template_name = 'showcase/examples.html'


class FeaturesView(TemplateView):
    template_name = 'showcase/features.html'


class AboutView(TemplateView):
    template_name = 'showcase/about.html'


class ContactView(FormView):
    template_name = 'showcase/contact.html'
    form_class = ContactForm
    success_url = reverse_lazy('showcase:contact')


    #Se maneja form_valid y form_invalid para mostrar mensajes de éxito o error al usuario usando Django messages framework
    def form_valid(self, form):
        Lead.objects.create_from_contact_form(form.cleaned_data, self.request)
        messages.success(self.request, "Gracias recibimos tu mensaje, te contactaremos pronto.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Hubo un error al enviar tu solicitud. Por favor, verifica los datos e intenta nuevamente.")
        return super().form_invalid(form)
    

class SignupView(FormView):
    """
    Public signup view for new business owners.
    
    Delegates onboarding logic to users.services.register_business_owner.
    This view only handles presentation (template, messages, redirects).
    """
    template_name = 'showcase/signup.html'
    form_class = SignupForm
    success_url = reverse_lazy('showcase:app_dashboard')

    def form_valid(self, form):
        """
        Handle successful form submission by calling onboarding service.
        
        The service handles:
        - User creation
        - Business creation with default theme
        - Role assignment (OWNER)
        - Current business context
        
        Returns:
            HttpResponseRedirect to success_url
        """
        email = form.cleaned_data['email']
        business_name = form.cleaned_data['business_name']
        password = form.cleaned_data['password']

        try:
            result = register_business_owner(
                email=email,
                password=password,
                business_name=business_name,
            )
            
            # Auto-login the newly registered user
            login(self.request, result['user'])
            messages.success(
                self.request,
                'Cuenta creada correctamente. Bienvenido a MatTech.'
            )
            
        except NoActiveThemeError as exc:
            messages.error(self.request, str(exc))
            return self.form_invalid(form)
        except OnboardingError as exc:
            messages.error(self.request, str(exc))
            return self.form_invalid(form)
        except Exception as exc:  # pragma: no cover - defensive fallback
            messages.error(
                self.request,
                'Ocurrió un error al crear la cuenta. Intenta nuevamente.'
            )
            return self.form_invalid(form)

        return super().form_valid(form)

    def form_invalid(self, form):
        """
        Handle validation errors by displaying them to the user.
        """
        for field_errors in form.errors.values():
            for error in field_errors:
                messages.error(self.request, error)
        return super().form_invalid(form)


class LoginView(AuthLoginView):
    """Secure login for showcase users with brute-force throttling."""

    template_name = 'showcase/login.html'
    form_class = SecureAuthenticationForm
    redirect_authenticated_user = True
    next_page = reverse_lazy('showcase:app_dashboard')

    MAX_LOGIN_ATTEMPTS = 5
    LOGIN_BLOCK_SECONDS = 15 * 60

    def dispatch(self, request, *args, **kwargs):
        if request.method.lower() == 'post' and self._is_locked_out(request):
            logger.warning(
                'auth.login.locked_out username=%s ip=%s',
                (request.POST.get('username') or '').strip().lower(),
                _get_client_ip(request),
            )
            messages.error(
                request,
                'Has superado el número de intentos permitidos. Intenta nuevamente en unos minutos.'
            )
            return self.render_to_response(self.get_context_data(form=self.get_form()))
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        self._clear_failed_attempts(self.request)

        remember_me = self.request.POST.get('remember-me')
        if not remember_me:
            # Session expires when browser closes if remember-me is not checked.
            self.request.session.set_expiry(0)

        user = form.get_user()
        logger.info(
            'auth.login.success user_id=%s email=%s ip=%s remember_me=%s',
            user.pk,
            user.email,
            _get_client_ip(self.request),
            bool(remember_me),
        )

        messages.success(self.request, 'Inicio de sesión exitoso.')
        return super().form_valid(form)

    def form_invalid(self, form):
        attempts = self._increment_failed_attempts(self.request)
        logger.warning(
            'auth.login.failed username=%s ip=%s attempts=%s',
            (self.request.POST.get('username') or '').strip().lower(),
            _get_client_ip(self.request),
            attempts,
        )
        messages.error(self.request, _('Correo o contraseña incorrectos.'))
        return super().form_invalid(form)

    def get_success_url(self):
        next_url = self.request.POST.get('next') or self.request.GET.get('next')
        if next_url and self._is_safe_redirect(next_url):
            return next_url
        return super().get_success_url()

    def get_success_url_allowed_hosts(self):
        hosts = super().get_success_url_allowed_hosts()
        host = self.request.get_host()
        if host:
            hosts = set(hosts)
            hosts.add(host)
        return hosts

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['redirect_next'] = self.request.POST.get('next') or self.request.GET.get('next') or ''
        return context

    def _is_safe_redirect(self, url):
        return url_has_allowed_host_and_scheme(
            url=url,
            allowed_hosts=self.get_success_url_allowed_hosts(),
            require_https=self.request.is_secure() and not settings.DEBUG,
        )

    def _attempt_cache_key(self, request):
        username = (request.POST.get('username') or '').strip().lower()
        ip = request.META.get('REMOTE_ADDR', '')
        return f'auth:login_attempts:{ip}:{username}'

    def _is_locked_out(self, request):
        attempts = cache.get(self._attempt_cache_key(request), 0)
        return attempts >= self.MAX_LOGIN_ATTEMPTS

    def _increment_failed_attempts(self, request):
        key = self._attempt_cache_key(request)
        try:
            attempts = cache.incr(key)
            cache.touch(key, self.LOGIN_BLOCK_SECONDS)
        except ValueError:
            attempts = 1
            cache.set(key, attempts, timeout=self.LOGIN_BLOCK_SECONDS)
        return attempts

    def _clear_failed_attempts(self, request):
        cache.delete(self._attempt_cache_key(request))


class LogoutView(AuthLogoutView):
    """Secure logout endpoint with POST-only behavior and user feedback."""

    next_page = reverse_lazy('showcase:home')
    http_method_names = ['post', 'options']

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            logger.info(
                'auth.logout.no_active_session ip=%s',
                _get_client_ip(request),
            )
            messages.warning(request, 'No hay una sesión activa para cerrar.')
            return redirect(self.get_default_redirect_url())

        if request.POST.get('confirm_logout') != '1':
            logger.warning(
                'auth.logout.invalid_request user_id=%s email=%s ip=%s',
                request.user.pk,
                request.user.email,
                _get_client_ip(request),
            )
            messages.error(request, 'Solicitud de cierre de sesión inválida.')
            return redirect(self.get_default_redirect_url())

        logger.info(
            'auth.logout.success user_id=%s email=%s ip=%s',
            request.user.pk,
            request.user.email,
            _get_client_ip(request),
        )
        messages.success(request, 'Sesión cerrada correctamente.')
        return super().post(request, *args, **kwargs)

    def get_default_redirect_url(self):
        next_url = self.request.POST.get('next')
        if next_url and url_has_allowed_host_and_scheme(
            url=next_url,
            allowed_hosts={self.request.get_host()},
            require_https=self.request.is_secure() and not settings.DEBUG,
        ):
            return next_url
        return str(self.next_page)
