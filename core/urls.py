from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('clinica/', include('clinica.urls')),
    path('accounts/', include('django.contrib.auth.urls')), 
    #path('', RedirectView.as_view(url='/clinica/agenda/')),
    path('', RedirectView.as_view(url='/clinica/')),
]
