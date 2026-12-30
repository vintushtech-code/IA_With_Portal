from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('kosh-governance-vault/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('compliance/', include('compliance.urls')),
    path('calculators/', include('calculators.urls')),
    path('portal/', include('portal.urls')),
    path('consultation/', include('consultations.urls')),
    path('', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
