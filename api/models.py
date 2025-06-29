from django.db import models
from django.contrib.auth.models import User

class Organization(models.Model):
    name = models.CharField(max_length=100, blank=True)
    organization_created_time = models.DateTimeField(auto_now=False, auto_now_add=True)

    def __str__(self):
        return f"{self.name}"

class Device(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    region = models.CharField(max_length=50, null=True, blank=True)
    operating_system = models.CharField(max_length=100, null=True, blank=True)
    cpu_cores = models.IntegerField(null=True, blank=True)
    ram_gb = models.IntegerField(null=True, blank=True)
    disk_gb = models.IntegerField(null=True, blank=True)
    availability_sla = models.CharField(max_length=10, null=True, blank=True)
    software = models.JSONField(blank=True, null=True)  # Store software list
    connection_type = models.CharField(max_length=10, choices=[("ssh", "SSH"), ("rdp", "RDP")], null=True, blank=True)
    comment = models.TextField(null=True, blank=True)
    is_locked = models.BooleanField(default=False, null=True, blank=True)
    proxmox_vmid = models.CharField(max_length=100, unique=True, null=True, blank=True)
    time_purchased = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    last_edited = models.DateTimeField(auto_now=True, null=True, blank=True)
    nodeexporterip = models.CharField(max_length=100, unique=True, null=True, blank=True)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True)

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

class DeviceEvent(models.Model):
    ACTION_CHOICES = [
        ('vm_created', 'VM Created'),
        ('vm_deleted', 'VM Deleted'),
        ('vm_updated', 'VM Updated'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='events')

    def __str__(self):
        return f"{self.device.name} - {self.user.username} - {self.action}"
