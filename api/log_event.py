from .models import DeviceEvent

def log_device_event(user, device, action, description=""):
    organization = getattr(user, 'userprofile', None).organization if hasattr(user, 'userprofile') else None

    DeviceEvent.objects.create(
        user=user,
        organization=organization,
        device=device,
        action=action,
        description=description
    )