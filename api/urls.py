from django.urls import path

from . import views

urlpatterns = [
    path("api/vms/get_all_info", views.vms_get_all_info, name="vms_get_all_info"),
    path("api/vm/get_all_info", views.vm_get_all_info, name="vm_get_all_info"),
    path("view_device", views.view_device, name="view_device"),
    path("view_devices", views.view_devices, name="view_devices"),
    path('api/cpu-usage/', views.cpu_usage),
    path('api/ram-usage/', views.ram_usage),
    path('api/disk-used/', views.disk_used),
    path('api/disk-free/', views.disk_free),
    path('api/network-in/', views.network_in),
    path('api/network-out/', views.network_out),
    path('api/uptime/', views.uptime),
    path('new_device', views.new_device),
    path("new_device/submit/", views.submit_new_device, name="submit_new_device"),
    path("signup", views.signup_user, name="signup_user"),
    path("login", views.login_user, name="login_user"),
    path("usersettings", views.usersettings, name="usersettings"),


]
