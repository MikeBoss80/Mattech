"""
Public URLs (Showcase Site)
This is loaded when NO tenant is detected
Shows MatTech's own website
"""

from django.urls import include, path
from apps.showcase import views
from apps.leads.views import PublicLeadCaptureView

app_name = "showcase"

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('pricing/', views.PricingView.as_view(), name='pricing'),
    path('examples/', views.ExamplesView.as_view(), name='examples'),
    path('features/', views.FeaturesView.as_view(), name='features'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('contact/', views.ContactView.as_view(), name='contact'),

    path('signup/', views.SignupView.as_view(), name='signup'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),

    # Public lead capture by business token
    path('capture/<str:token>/', PublicLeadCaptureView.as_view(), name='public_lead_capture'),

    # Authenticated product shell
    path('app/', include('apps.workspace.urls')),
]