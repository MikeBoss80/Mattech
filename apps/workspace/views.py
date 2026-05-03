from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Q
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView
from django.http import JsonResponse

from apps.leads.models import Lead, LeadNote, LeadStatusHistory, PublicLeadCaptureEndpoint
from apps.leads.services import get_or_create_public_capture_endpoint
from apps.core.mixins import PermissionRequiredMixin, capability_check
from apps.core.permissions import Capabilities


class AppShellView(LoginRequiredMixin, TemplateView):
    """Base authenticated shell for post-login product modules."""

    template_name = 'workspace/module.html'
    login_url = reverse_lazy('showcase:login')
    section_key = 'dashboard'
    section_title = 'Dashboard'
    section_description = 'Resumen general de tu operacion digital.'
    section_primary_action = 'Accion principal'
    section_primary_url = '#'

    sidebar_groups = [
        {
            'key': 'dashboard',
            'label': None,
            'items': [
                {'key': 'dashboard', 'label': 'Dashboard', 'url_name': 'showcase:app_dashboard', 'icon': 'home'},
            ],
        },
        {
            'key': 'core',
            'label': 'Core',
            'items': [
                {'key': 'pages', 'label': 'Pages', 'url_name': 'showcase:app_pages', 'icon': 'pages'},
                {'key': 'leads', 'label': 'Leads', 'url_name': 'showcase:app_leads', 'icon': 'leads'},
                {'key': 'catalog', 'label': 'Catalog', 'url_name': 'catalog:dashboard', 'icon': 'catalog'},
                {'key': 'contacts', 'label': 'Contacts', 'url_name': 'showcase:app_contacts', 'icon': 'contacts'},
            ],
        },
        {
            'key': 'growth',
            'label': 'Growth',
            'items': [
                {'key': 'analytics', 'label': 'Analytics', 'url_name': 'showcase:app_analytics', 'icon': 'analytics'},
            ],
        },
        {
            'key': 'system',
            'label': 'System',
            'items': [
                {'key': 'theme', 'label': 'Theme', 'url_name': 'showcase:app_theme', 'icon': 'theme'},
                {'key': 'users', 'label': 'Users', 'url_name': 'showcase:app_users', 'icon': 'users'},
                {'key': 'domain', 'label': 'Domain', 'url_name': 'showcase:app_domain', 'icon': 'domain'},
                {'key': 'settings', 'label': 'Settings', 'url_name': 'showcase:app_settings', 'icon': 'settings'},
            ],
        },
    ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                'section_key': self.section_key,
                'section_title': self.section_title,
                'section_description': self.section_description,
                'section_primary_action': self.section_primary_action,
                'section_primary_url': self.section_primary_url,
                'sidebar_groups': self._resolved_sidebar_groups(),
                'current_business': getattr(self.request.user, 'current_business', None),
            }
        )
        return context

    def _resolved_sidebar_groups(self):
        resolved = []
        for group in self.sidebar_groups:
            items = []
            for item in group['items']:
                items.append(
                    {
                        **item,
                        'url': reverse_lazy(item['url_name']),
                        'is_active': item['key'] == self.section_key,
                    }
                )
            resolved.append({'key': group['key'], 'label': group['label'], 'items': items})
        return resolved


class AppDashboardView(AppShellView):
    section_key = 'dashboard'
    section_title = 'Dashboard'
    section_description = 'Vista general con el estado actual de tu presencia digital.'
    section_primary_action = 'Nueva pagina'
    section_primary_url = reverse_lazy('showcase:app_pages')


class AppPagesView(AppShellView):
    section_key = 'pages'
    section_title = 'Pages'
    section_description = 'Gestiona secciones y estructura publica de tu sitio.'
    section_primary_action = 'Crear pagina'
    section_primary_url = '#'


class AppLeadsView(AppShellView):
    template_name = 'workspace/leads/list.html'
    section_key = 'leads'
    section_title = 'Leads'
    section_description = 'Centraliza leads y define el siguiente paso comercial.'
    section_primary_action = 'Filtrar leads'
    section_primary_url = reverse_lazy('showcase:app_leads')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        status_filter = (self.request.GET.get('status') or '').strip().lower()
        search_query = (self.request.GET.get('q') or '').strip()

        valid_statuses = {value for value, _ in Lead.Status.choices}
        if status_filter and status_filter not in valid_statuses:
            status_filter = ''

        leads_qs = self._get_business_scoped_queryset()
        if status_filter:
            leads_qs = leads_qs.filter(status=status_filter)
        if search_query:
            leads_qs = leads_qs.filter(
                Q(name__icontains=search_query)
                | Q(email__icontains=search_query)
                | Q(phone__icontains=search_query)
            )

        leads_qs = leads_qs.order_by('-created_at')
        paginator = Paginator(leads_qs, 12)
        page_number = self.request.GET.get('page') or 1
        page_obj = paginator.get_page(page_number)

        query_params = self.request.GET.copy()
        query_params.pop('page', None)
        query_string = query_params.urlencode()

        context.update(
            {
                'leads': page_obj.object_list,
                'page_obj': page_obj,
                'status_choices': Lead.Status.choices,
                'active_status': status_filter,
                'search_query': search_query,
                'query_string': query_string,
                'current_path': self.request.get_full_path(),
                'public_capture_url': self._get_public_capture_url(),
            }
        )
        return context

    def _get_business_scoped_queryset(self):
        current_business = getattr(self.request.user, 'current_business', None)
        if current_business:
            return Lead.objects.filter(scope=Lead.Scope.TENANT, business=current_business)
        return Lead.objects.filter(scope=Lead.Scope.PLATFORM)

    def _get_public_capture_url(self):
        current_business = getattr(self.request.user, 'current_business', None)
        if not current_business:
            return ''
        endpoint = get_or_create_public_capture_endpoint(current_business)
        relative = reverse_lazy('showcase:public_lead_capture', kwargs={'token': endpoint.token})
        return self.request.build_absolute_uri(relative)


class AppLeadDetailView(AppShellView):
    template_name = 'workspace/leads/detail.html'
    section_key = 'leads'
    section_title = 'Lead detail'
    section_description = 'Detalle de lead y acciones de seguimiento.'
    section_primary_action = 'Volver a leads'
    section_primary_url = reverse_lazy('showcase:app_leads')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        lead = self._get_scoped_lead()
        context.update(
            {
                'lead': lead,
                'status_choices': Lead.Status.choices,
                'lead_notes': lead.notes.select_related('created_by').order_by('-created_at'),
                'status_history': lead.status_history.select_related('changed_by').order_by('-created_at')[:10],
            }
        )
        return context

    def _get_scoped_lead(self):
        current_business = getattr(self.request.user, 'current_business', None)
        queryset = Lead.objects.all()
        if current_business:
            queryset = queryset.filter(scope=Lead.Scope.TENANT, business=current_business)
        else:
            queryset = queryset.filter(scope=Lead.Scope.PLATFORM)
        return get_object_or_404(queryset, uuid=self.kwargs['lead_uuid'])


class AppLeadStatusUpdateView(PermissionRequiredMixin, View):
    login_url = reverse_lazy('showcase:login')
    required_capability = Capabilities.LEADS_UPDATE_STATUS
    permission_denied_message = 'No tienes permiso para cambiar el estado de leads.'
    permission_denied_url = reverse_lazy('showcase:app_leads')

    def post(self, request, lead_uuid):
        lead = self._get_scoped_lead(request, lead_uuid)
        next_url = request.POST.get('next') or reverse_lazy('showcase:app_lead_detail', kwargs={'lead_uuid': lead.uuid})

        new_status = (request.POST.get('status') or '').strip().lower()
        valid_statuses = {value for value, _ in Lead.Status.choices}
        if new_status not in valid_statuses:
            messages.error(request, 'Estado no válido para este lead.')
            return redirect(next_url)

        if lead.status != new_status:
            old_status = lead.status
            lead.status = new_status
            lead.save(update_fields=['status', 'updated_at'])
            LeadStatusHistory.objects.create(
                lead=lead,
                from_status=old_status,
                to_status=new_status,
                changed_by=request.user,
            )
            messages.success(request, 'Estado del lead actualizado correctamente.')
        else:
            messages.info(request, 'El lead ya se encontraba en ese estado.')

        return redirect(next_url)

    @staticmethod
    def _get_scoped_lead(request, lead_uuid):
        current_business = getattr(request.user, 'current_business', None)
        queryset = Lead.objects.all()
        if current_business:
            queryset = queryset.filter(scope=Lead.Scope.TENANT, business=current_business)
        else:
            queryset = queryset.filter(scope=Lead.Scope.PLATFORM)
        return get_object_or_404(queryset, uuid=lead_uuid)


class AppLeadNoteCreateView(PermissionRequiredMixin, View):
    login_url = reverse_lazy('showcase:login')
    required_capability = Capabilities.LEADS_ADD_NOTE
    permission_denied_message = 'No tienes permiso para agregar notas a leads.'
    permission_denied_url = reverse_lazy('showcase:app_leads')

    def post(self, request, lead_uuid):
        lead = AppLeadStatusUpdateView._get_scoped_lead(request, lead_uuid)
        note_text = (request.POST.get('note') or '').strip()

        if len(note_text) < 3:
            messages.error(request, 'La nota es demasiado corta.')
            return redirect(reverse_lazy('showcase:app_lead_detail', kwargs={'lead_uuid': lead.uuid}))

        LeadNote.objects.create(
            lead=lead,
            note=note_text,
            created_by=request.user,
        )
        messages.success(request, 'Nota agregada correctamente.')
        return redirect(reverse_lazy('showcase:app_lead_detail', kwargs={'lead_uuid': lead.uuid}))


class AppContactsView(AppShellView):
    section_key = 'contacts'
    section_title = 'Contacts'
    section_description = 'Administra contactos y su contexto dentro del embudo.'
    section_primary_action = 'Nuevo contacto'
    section_primary_url = '#'


class AppAnalyticsView(AppShellView):
    section_key = 'analytics'
    section_title = 'Analytics'
    section_description = 'Metricas clave para optimizar crecimiento y conversion.'
    section_primary_action = 'Ver reporte'
    section_primary_url = '#'


class AppThemeView(AppShellView):
    section_key = 'theme'
    section_title = 'Theme'
    section_description = 'Gestiona identidad visual, paleta y estilo global de marca.'
    section_primary_action = 'Editar tema'
    section_primary_url = '#'


class AppUsersView(AppShellView):
    section_key = 'users'
    section_title = 'Users'
    section_description = 'Administra miembros del equipo, roles y accesos del negocio.'
    section_primary_action = 'Invitar usuario'
    section_primary_url = '#'


class AppDomainView(AppShellView):
    section_key = 'domain'
    section_title = 'Domain'
    section_description = 'Configura dominio personalizado y estado tecnico de publicacion.'
    section_primary_action = 'Conectar dominio'
    section_primary_url = '#'


class AppSettingsView(AppShellView):
    section_key = 'settings'
    section_title = 'Settings'
    section_description = 'Configura parametros globales de negocio y cuenta.'
    section_primary_action = 'Actualizar configuracion'
    section_primary_url = '#'


class AppLeadCaptureSettingsView(PermissionRequiredMixin, AppShellView):
    """
    Settings panel for public lead capture configuration.
    
    Displays:
    - Current capture token (read-only)
    - Public capture URL
    - Token rotation button
    - Activity log (when token was last rotated)
    """
    template_name = 'workspace/leads/capture_settings.html'
    section_key = 'leads'
    section_title = 'Lead Capture Settings'
    section_description = 'Configura tu formulario de captura publica de leads.'
    section_primary_action = 'Volver a leads'
    section_primary_url = reverse_lazy('showcase:app_leads')
    
    required_capability = Capabilities.LEADS_MANAGE_PUBLIC_CAPTURE
    permission_denied_message = 'No tienes permiso para gestionar la captura de leads.'
    permission_denied_url = reverse_lazy('showcase:app_leads')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_business = getattr(self.request.user, 'current_business', None)
        
        if current_business:
            endpoint = get_or_create_public_capture_endpoint(current_business)
            public_url = self._build_public_capture_url(endpoint)
            context.update({
                'endpoint': endpoint,
                'public_capture_url': public_url,
                'token_display': endpoint.token[:8] + '...' + endpoint.token[-8:],
                'token_full': endpoint.token,
            })
        else:
            context.update({
                'endpoint': None,
                'public_capture_url': '',
                'token_display': '',
                'token_full': '',
            })
        
        return context
    
    def post(self, request, *args, **kwargs):
        """Handle token rotation POST request."""
        action = (request.POST.get('action') or '').strip().lower()
        
        if action != 'rotate_token':
            messages.error(request, 'Accion no valida.')
            return redirect(reverse_lazy('showcase:app_lead_capture_settings'))
        
        current_business = getattr(request.user, 'current_business', None)
        if not current_business:
            messages.error(request, 'No hay negocio asociado.')
            return redirect(reverse_lazy('showcase:app_leads'))
        
        try:
            endpoint = get_or_create_public_capture_endpoint(current_business)
            old_token = endpoint.token[:8]
            endpoint.rotate_token()
            
            messages.success(
                request,
                f'Token regenerado exitosamente. El token anterior (que comienza con {old_token}...) ya no es valido.'
            )
        except Exception as e:
            messages.error(request, f'Error al rotar token: {str(e)}')
        
        return redirect(reverse_lazy('showcase:app_lead_capture_settings'))
    
    def _build_public_capture_url(self, endpoint):
        """Build absolute public URL for lead capture."""
        relative = reverse_lazy('showcase:public_lead_capture', kwargs={'token': endpoint.token})
        return self.request.build_absolute_uri(relative)


class AppLeadEmbedSnippetView(PermissionRequiredMixin, TemplateView):
    """
    Embed snippet generator for public lead capture.
    
    GET: Renders HTML page with embed options
    GET + Accept: application/json: Returns JSON with snippets for JavaScript consumption
    """
    template_name = 'workspace/leads/embed_snippets.html'
    required_capability = Capabilities.LEADS_MANAGE_PUBLIC_CAPTURE
    permission_denied_message = 'No tienes permiso para generar snippets.'
    permission_denied_url = reverse_lazy('showcase:app_leads')
    
    def get(self, request, *args, **kwargs):
        """Handle GET requests - return HTML or JSON based on Accept header."""
        output_format = (request.GET.get('format') or '').strip().lower()
        if output_format == 'json':
            return self._get_json_response(request)

        # Check if requesting JSON (AJAX)
        accept_header = request.headers.get('accept', '')
        if 'application/json' in accept_header or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return self._get_json_response(request)
        
        # Otherwise return HTML page
        return super().get(request, *args, **kwargs)
    
    def _get_json_response(self, request) -> JsonResponse:
        """Return snippets as JSON for AJAX consumption."""
        current_business = getattr(request.user, 'current_business', None)
        
        if not current_business:
            return JsonResponse({
                'error': 'No hay negocio asociado',
                'code': 'NO_BUSINESS'
            }, status=400)
        
        try:
            endpoint = get_or_create_public_capture_endpoint(current_business)
            public_url = self._build_public_capture_url(request, endpoint)
            
            # Generate iframe snippet
            iframe_html = self._generate_iframe_snippet(public_url, current_business)
            
            # Generate script snippet (lightweight form injection)
            script_html = self._generate_script_snippet(public_url)
            
            return JsonResponse({
                'success': True,
                'iframe_html': iframe_html,
                'script_html': script_html,
                'public_url': public_url,
            })
        except Exception as e:
            return JsonResponse({
                'error': str(e),
                'code': 'GENERATION_ERROR'
            }, status=500)
    
    @staticmethod
    def _build_public_capture_url(request, endpoint):
        """Build absolute public URL."""
        relative = reverse_lazy('showcase:public_lead_capture', kwargs={'token': endpoint.token})
        return request.build_absolute_uri(relative)
    
    @staticmethod
    def _generate_iframe_snippet(url: str, business) -> str:
        """Generate ready-to-use iframe HTML snippet."""
        sanitized_name = business.name.replace('"', '&quot;')
        return f'''<!-- Formulario de captura de leads para {sanitized_name} -->
<iframe 
  src="{url}" 
  title="Formulario de contacto {sanitized_name}"
  width="100%" 
  height="500" 
  style="border: none; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);"
  loading="lazy"
  allow="forms">
</iframe>'''
    
    @staticmethod
    def _generate_script_snippet(url: str) -> str:
        """Generate lightweight script for form injection into external websites."""
        return f'''<!-- Script de captura de leads -->
<script>
(function() {{
  var capture_url = "{url}";
  var container_id = "mattech-lead-form-container";
  
  // Buscar contenedor o crear uno
  var container = document.getElementById(container_id);
  if (!container) {{
    console.warn("MatTech: No se encontro contenedor con id='mattech-lead-form-container'");
    return;
  }}
  
  // Crear iframe
  var iframe = document.createElement("iframe");
  iframe.src = capture_url;
  iframe.title = "Formulario de contacto";
  iframe.width = "100%";
  iframe.height = "500";
  iframe.style.border = "none";
  iframe.style.borderRadius = "8px";
  iframe.style.boxShadow = "0 2px 8px rgba(0,0,0,0.1)";
  iframe.loading = "lazy";
  
  container.appendChild(iframe);
}})();
</script>'''
