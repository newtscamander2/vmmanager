from django.urls import path

from . import views

urlpatterns = [
    path("api/vms/get_all_info", views.vms_get_all_info, name="vms_get_all_info"),
    path("api/vm/get_all_info", views.vm_get_all_info, name="vm_get_all_info"),
    path("view_device", views.view_device, name="view_device"),
    path("view_devices", views.view_devices, name="view_devices"),


]
