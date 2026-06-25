from django.urls import path
from . import views

app_name = 'leads'

urlpatterns = [
    path('', views.lead_list, name='lead_list'),
    path('add/', views.lead_add, name='lead_add'),
    path('export/', views.export_leads_csv, name='export_csv'),
    path('<int:pk>/', views.lead_detail, name='lead_detail'),
    path('<int:pk>/edit/', views.lead_edit, name='lead_edit'),
    path('<int:pk>/delete/', views.lead_delete, name='lead_delete'),
    path('<int:pk>/delete-ajax/', views.lead_delete_ajax, name='lead_delete_ajax'),
    path('<int:pk>/ai-priority/', views.lead_ai_priority, name='lead_ai_priority'),
    path('<int:pk>/email/', views.lead_email, name='lead_email'),
    path('<int:pk>/assign/', views.lead_assign, name='lead_assign'),
]