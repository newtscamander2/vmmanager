from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import UserProfile, Organization, DeviceEvent, Device

admin.site.register(UserProfile)
admin.site.register(Organization)
admin.site.register(DeviceEvent)
admin.site.register(Device)
