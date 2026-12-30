from django.urls import path
from . import views

app_name = 'consultations'

urlpatterns = [
    path('', views.consultation_view, name='book'),
    path('track/', views.track_booking_view, name='track'),
]
