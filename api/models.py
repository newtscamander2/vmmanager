from django.db import models
from django.contrib.auth.models import User

class DataCenter(models.Model):
    name = models.CharField(max_length=100)
    region = models.CharField(max_length=100)

class Organization(models.Model):
    name = models.CharField(max_length=100)
    created = models.DateTimeField()
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)

class Customer(User):
    professional_role = models.CharField(max_length=100)
    region = models.ForeignKey(DataCenter, on_delete=models.SET_NULL, null=True)

class Node(models.Model):
    name = models.CharField(max_length=100)
    region = models.CharField(max_length=100)
    data_center = models.ForeignKey(DataCenter, on_delete=models.CASCADE)
    ip = models.GenericIPAddressField()

class Device(models.Model):
    name = models.CharField(max_length=100)
    device_id = models.CharField(max_length=100, unique=True)
    comment = models.TextField()
    ip = models.GenericIPAddressField()
    hostname = models.CharField(max_length=100)
    organization_owner = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True)
    is_ansible_installed = models.BooleanField(default=False)
    time_purchased = models.DateTimeField()
    node = models.ForeignKey(Node, on_delete=models.SET_NULL, null=True)
    last_edited = models.DateTimeField(auto_now=True)
    purchased_by = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True)
    locked = models.BooleanField(default=False)
    monitoring_enabled = models.BooleanField(default=False)
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True, related_name='device_organization')
    ssh_port = models.IntegerField()
    rdp_port = models.IntegerField()
    storage_bought = models.IntegerField()
    cpu_bought = models.IntegerField()
    ram_bought = models.IntegerField()
    disk_bought = models.IntegerField()
    grafana_id = models.CharField(max_length=100)
    last_os_update = models.DateTimeField()
    monthly_payment = models.DecimalField(max_digits=10, decimal_places=2)
    next_payment_date = models.DateField()
    last_payment_date = models.DateField()
    automatic_renewal = models.BooleanField(default=False)
    support_tier = models.CharField(max_length=50)
    bought_availability = models.BooleanField(default=False)
    os = models.CharField(max_length=100)

class DeviceCustomField(models.Model):
    device = models.ForeignKey(Device, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    value = models.CharField(max_length=255)

class NetworkRule(models.Model):
    # Define fields for NetworkRule
    pass

class NetworkGroup(models.Model):
    # Define fields for NetworkGroup
    pass

class DevicePolicy(models.Model):
    # Define fields for DevicePolicy
    pass

class Webhook(models.Model):
    CHANNEL_CHOICES = [
        ('slack', 'Slack'),
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('web-request', 'Web Request'),
    ]
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES)
    formatting = models.CharField(max_length=100)

class Event(models.Model):
    value = models.CharField(max_length=255)
    # Consider adding more fields to describe the event, such as timestamp, related device, etc.
