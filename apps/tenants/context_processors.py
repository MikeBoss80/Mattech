"""
Context processor for tenant data
"""


def tenant_context(request):
    """
    Add tenant to template context
    """
    context = {
        'tenant': getattr(request, 'tenant', None),
        'is_tenant_site': getattr(request, 'tenant', None) is not None,
    }
    
    if context['tenant']:
        context['business'] = context['tenant']  # Alias for convenience
    
    return context
