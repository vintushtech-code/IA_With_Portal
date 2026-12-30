from django.urls import path
from . import views

app_name = 'portal'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('portfolio/', views.portfolio_view, name='portfolio'),
    path('goals/', views.goals_view, name='goals'),
    path('risk-profile/', views.risk_profile_view, name='risk_profile'),
    path('recommendations/', views.recommendations_view, name='recommendations'),
    path('recommendations/<int:rec_id>/acknowledge/', views.acknowledge_recommendation, name='ack_rec'),
    path('agreements/', views.agreements_view, name='agreements'),
    path('vault/', views.vault_view, name='vault'),
    path('messages/', views.messages_view, name='messages'),
]
