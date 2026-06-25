from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls')),
    path('leads/', include('leads.urls')),
    path('accounts/', include('accounts.urls')),
    path('portal/', include('portal.urls')),
]