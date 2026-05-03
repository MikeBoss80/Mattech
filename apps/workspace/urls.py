from django.urls import path, include

from . import views

urlpatterns = [
    path('', views.AppDashboardView.as_view(), name='app_dashboard'),
    path('pages/', views.AppPagesView.as_view(), name='app_pages'),
    path('leads/', views.AppLeadsView.as_view(), name='app_leads'),
    path('leads/<uuid:lead_uuid>/', views.AppLeadDetailView.as_view(), name='app_lead_detail'),
    path('leads/<uuid:lead_uuid>/status/', views.AppLeadStatusUpdateView.as_view(), name='app_lead_status_update'),
    path('leads/<uuid:lead_uuid>/notes/', views.AppLeadNoteCreateView.as_view(), name='app_lead_note_create'),
    path('leads/capture/settings/', views.AppLeadCaptureSettingsView.as_view(), name='app_lead_capture_settings'),
    path('leads/capture/embed-snippets/', views.AppLeadEmbedSnippetView.as_view(), name='app_lead_embed_snippets'),
    
    # Catalog CRUD views
    path('catalog/', include('apps.catalog.urls', namespace='catalog')),
    
    path('contacts/', views.AppContactsView.as_view(), name='app_contacts'),
    path('analytics/', views.AppAnalyticsView.as_view(), name='app_analytics'),
    path('theme/', views.AppThemeView.as_view(), name='app_theme'),
    path('users/', views.AppUsersView.as_view(), name='app_users'),
    path('domain/', views.AppDomainView.as_view(), name='app_domain'),
    path('settings/', views.AppSettingsView.as_view(), name='app_settings'),
]
