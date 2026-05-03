"""
Tenant URLs
This is loaded when a tenant IS detected
Shows the client's website
"""
from django.urls import path
from apps.pages import views

app_name = 'tenant'

urlpatterns = [
    # Dynamic page rendering
    path('', views.TenantPageView.as_view(), name='home'),
    path('<slug:slug>/', views.TenantPageView.as_view(), name='page'),
    
    # Special pages
    path('contact/submit/', views.ContactSubmitView.as_view(), name='contact_submit'),
    path('booking/submit/', views.BookingSubmitView.as_view(), name='booking_submit'),
]
