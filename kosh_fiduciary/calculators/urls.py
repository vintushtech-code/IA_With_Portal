from django.urls import path
from . import views

app_name = 'calculators'

urlpatterns = [
    path('', views.calculator_hub_view, name='hub'),
    path('<slug:slug>/', views.calculator_detail_view, name='detail'),
]
