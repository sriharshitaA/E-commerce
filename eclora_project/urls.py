from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),                    # Optional admin access
    path('', include('eclora_app.urls')),               # All eclora_app routes, including index
    path('cart/', include('cart.urls')), 
] 
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
