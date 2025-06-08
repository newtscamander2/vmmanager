from django.urls import path

from . import views

urlpatterns = [
    path("vms/get_all_info", views.vms_get_all_info, name="vms_get_all_info"),
]
