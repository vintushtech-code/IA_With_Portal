from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('services/', views.services_view, name='services'),
    path('fees/', views.fees_view, name='fees'),
    path('insights/', views.insights_view, name='insights'),
    path('insights/<slug:slug>/', views.insight_detail_view, name='insight_detail'),
    path('case-studies/', views.case_studies_view, name='case_studies'),
    path('contact/', views.contact_view, name='contact'),
]
