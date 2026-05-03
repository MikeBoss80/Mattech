"""
Views for tenant pages
"""
from django.views.generic import TemplateView, View
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from .models import Page


class TenantPageView(TemplateView):
    """
    Render a page for a tenant
    """
    def get_template_names(self):
        # Get tenant from request (injected by middleware)
        tenant = self.request.tenant
        if not tenant:
            return ['404.html']
        
        # Get theme template directory
        theme = tenant.theme
        return [f"{theme.template_directory}page.html"]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        tenant = self.request.tenant
        slug = self.kwargs.get('slug', '')
        
        if slug:
            page = get_object_or_404(
                Page,
                business=tenant,
                slug=slug,
                status='published'
            )
        else:
            # Homepage
            page = Page.objects.filter(
                business=tenant,
                is_homepage=True,
                status='published'
            ).first()
        
        context['page'] = page
        context['sections'] = page.page_sections.filter(is_visible=True).order_by('order')
        
        return context


class Contact SubmitView(View):
    """Handle contact form submissions"""
    def post(self, request):
        # TODO: Implement contact form handling
        return JsonResponse({'status': 'success'})


class Booking SubmitView(View):
    """Handle booking form submissions"""
    def post(self, request):
        # TODO: Implement booking handling
        return JsonResponse({'status': 'success'})
