from django.urls import path

from . import views

from django.urls import path, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
   openapi.Info(
      title="My API",
      default_version='v1',
      description="API documentation",
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)


urlpatterns = [
    path("api/vms/get_all_info", views.vms_get_all_info, name="vms_get_all_info"),
    path("api/vm/get_all_info", views.vm_get_all_info, name="vm_get_all_info"),
    path("view_device", views.view_device, name="view_device"),
    path("view_devices", views.view_devices, name="view_devices"),
    path('api/cpu-usage/', views.cpu_usage),
    path('api/ram-usage/', views.ram_usage),
    path('api/disk-read-usage/', views.disk_read_usage),
    path('api/disk-write-usage/', views.disk_write_usage),

    
    path('new_device', views.new_device),
    path("new_device/submit/", views.submit_new_device, name="submit_new_device"),
    path("signup", views.signup_user, name="signup_user"),
    path("login", views.login_user, name="login_user"),
    path("usersettings", views.usersettings, name="usersettings"),
    path('prometheus/targets/', views.prometheus_targets),
    path('organization_overview', views.organization_overview),

    path('api/network-receive-bytes/', views.network_receive_bytes),
    path('api/network-transmit-bytes/', views.network_transmit_bytes),
    path('api/network-receive-packets/', views.network_receive_packets),
    path('api/network-transmit-packets/', views.network_transmit_packets),
    path('api/network-receive-errors/', views.network_receive_errors),
    path('api/network-transmit-errors/', views.network_transmit_errors),


    # Swagger UI:
    re_path(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    
    # Redoc UI:
    re_path(r'^redoc/$', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # Raw OpenAPI schema:
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),


]