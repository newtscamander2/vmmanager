from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Device

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    pass
