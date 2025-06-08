from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    DataCenter, Organization, Customer, Node, Device,
    DeviceCustomField, NetworkRule, NetworkGroup,
    DevicePolicy, Webhook, Event
)

# Register the DataCenter model
@admin.register(DataCenter)
class DataCenterAdmin(admin.ModelAdmin):
    list_display = ('name', 'region')
    search_fields = ('name', 'region')

# Register the Organization model
@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'created', 'parent')
    search_fields = ('name',)

# Register the Customer model
@admin.register(Customer)
class CustomerAdmin(UserAdmin):
    list_display = ('username', 'email', 'professional_role', 'region')
    search_fields = ('username', 'email', 'professional_role')
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('professional_role', 'region')}),
    )

# Register the Node model
@admin.register(Node)
class NodeAdmin(admin.ModelAdmin):
    list_display = ('name', 'region', 'data_center', 'ip')
    search_fields = ('name', 'ip')

# Register the Device model
@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('name', 'device_id', 'ip', 'hostname', 'organization_owner')
    search_fields = ('name', 'device_id', 'ip', 'hostname')

# Register the DeviceCustomField model
@admin.register(DeviceCustomField)
class DeviceCustomFieldAdmin(admin.ModelAdmin):
    list_display = ('device', 'name', 'value')
    search_fields = ('name', 'value')

# Register the NetworkRule model
@admin.register(NetworkRule)
class NetworkRuleAdmin(admin.ModelAdmin):
    pass

# Register the NetworkGroup model
@admin.register(NetworkGroup)
class NetworkGroupAdmin(admin.ModelAdmin):
    pass

# Register the DevicePolicy model
@admin.register(DevicePolicy)
class DevicePolicyAdmin(admin.ModelAdmin):
    pass

# Register the Webhook model
@admin.register(Webhook)
class WebhookAdmin(admin.ModelAdmin):
    list_display = ('channel', 'formatting')
    search_fields = ('channel',)

# Register the Event model
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('value',)
    search_fields = ('value',)
