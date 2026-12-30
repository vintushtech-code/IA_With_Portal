from django.urls import path
from . import views

app_name = 'compliance'

urlpatterns = [
    path('', views.compliance_hub_view, name='hub'),
    path('investor-charter/', views.investor_charter_view, name='investor_charter'),
    path('complaints/', views.complaints_view, name='complaints'),
    path('mitc/', views.mitc_view, name='mitc'),
    path('privacy-policy/', views.legal_page_view, {'doc_key': 'privacy'}, name='privacy'),
    path('terms-and-conditions/', views.legal_page_view, {'doc_key': 'terms'}, name='terms'),
    path('aml-kyc/', views.legal_page_view, {'doc_key': 'aml'}, name='aml'),
    path('disclaimer/', views.legal_page_view, {'doc_key': 'disclaimer'}, name='disclaimer'),
]
