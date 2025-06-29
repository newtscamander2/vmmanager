from django.shortcuts import render
from django.http import JsonResponse
from proxmoxer.core import ResourceException
from .proxmox_utils import get_all_vm_info, get_single_vm_info
import requests
import time
from datetime import datetime, timedelta
import os
from django.conf import settings
import json
from django.shortcuts import render, redirect
from .forms import SignUpForm, LoginForm
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from .forms import UserSettingsForm
from datetime import datetime, timedelta
import requests
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.shortcuts import get_object_or_404
from .models import Device
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Device
from .proxmox_utils import connect_to_proxmox, clone_vm_from_template
import logging
from django.http import JsonResponse
from .models import Device
import pytz

def prometheus_targets(request):
    targets = [f"{device.nodeexporterip}:9100" for device in Device.objects.exclude(nodeexporterip="")]
    return JsonResponse([{
        "targets": targets,
        "labels": {"job": "devices"}
    }], safe=False)


def signup_user(response):
    if response.method == "POST":
        form = SignUpForm(response.POST)

        if form.is_valid():
            form.save()
            return redirect("/login")
    else:
        form = SignUpForm()

    return render(response, "signup.html", {"form": form})

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import UserSettingsForm
from .models import UserProfile

@login_required
def usersettings(request):
    if request.method == "POST":
        form = UserSettingsForm(request.POST, instance=request.user, user=request.user)
        if form.is_valid():
            form.save()
            organization = form.cleaned_data.get('organization')
            profile, _ = UserProfile.objects.get_or_create(user=request.user)
            profile.organization = organization
            profile.save()
            return redirect('usersettings')  # or your desired redirect
    else:
        form = UserSettingsForm(instance=request.user, user=request.user)

    return render(request, "usersettings.html", {"form": form})


def login_user(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("/view_devices")
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    return render(request, "login.html", {"form": form})


from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def view_devices(request):
    user_org = getattr(request.user.userprofile, 'organization', None)
    if not user_org:
        devices = []  # Or maybe no devices if no org assigned
    else:
        devices = Device.objects.filter(organization=user_org)

    try:
        proxmox_vms = get_all_vm_info()  # Assume returns a list of VM dicts with 'vmid', 'status', 'config'
    except Exception as e:
        proxmox_vms = []
        print(f"Error retrieving VMs: {e}")

    # Create dict for quick lookup by proxmox_vmid (string keys)
    proxmox_vms_dict = {str(vm['vmid']): vm for vm in proxmox_vms}

    # Enrich each device with Proxmox info or fallback message
    devices_with_proxmox = []
    for device in devices:
        proxmox_data = proxmox_vms_dict.get(str(device.proxmox_vmid))
        if proxmox_data:
            status = proxmox_data.get('status', {}).get('status', 'Unknown')
            memory = proxmox_data.get('config', {}).get('memory', 'Unknown')
            cores = proxmox_data.get('config', {}).get('cores', 'Unknown')
        else:
            status = "has been deleted in proxmox"
            memory = "-"
            cores = "-"

        devices_with_proxmox.append({
            'device': device,
            'status': status,
            'memory': memory,
            'cores': cores,
        })

    context = {
        'devices_with_proxmox': devices_with_proxmox,
    }
    return render(request, 'devices.html', context)


from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Count
from .models import Device

@login_required
def organization_overview(request):
    user_org = getattr(request.user.userprofile, 'organization', None)
    if not user_org:
        return render(request, 'organization-overview.html')

    number_of_vms_in_user_org = Device.objects.filter(organization=user_org).count()

    # Pie chart for region distribution
    region_distribution = (
        Device.objects
        .filter(organization=user_org)
        .values('region')
        .annotate(count=Count('id'))
    )
    region_labels = [entry['region'] or "Unknown" for entry in region_distribution]
    region_data = [entry['count'] for entry in region_distribution]

    # Pie chart for operating system distribution
    os_distribution = (
        Device.objects
        .filter(organization=user_org)
        .values('operating_system')
        .annotate(count=Count('id'))
    )
    os_labels = [entry['operating_system'] or "Unknown" for entry in os_distribution]
    os_data = [entry['count'] for entry in os_distribution]

    context = {
        'number_of_vms_in_user_org': number_of_vms_in_user_org,
        'device_charts': {
            'region': {
                'labels': region_labels,
                'data': region_data,
            },
            'os': {
                'labels': os_labels,
                'data': os_data,
            }
        }
    }

    return render(request, 'organization-overview.html', context)

def new_device(request):
    pricing_path = os.path.join(settings.BASE_DIR, 'pricing/pricing.json')
    with open(pricing_path, 'r') as file:
        pricing = json.load(file)

    cpu_options = list(pricing['cpu'].keys())
    ram_options = list(pricing['ram'].keys())
    disk_options = list(pricing['disk'].keys())
    availability_options = list(pricing['availability'].keys())
    software_options = ['Brave', 'Firefox']
    os_options = ['Ubuntu Linux', 'Kali Linux']

    return render(request, 'new_device.html', {
        'pricing': pricing,
        'cpu_options': cpu_options,
        'ram_options': ram_options,
        'disk_options': disk_options,
        'availability_options': availability_options,
        'software_options': software_options,
        'os_options': os_options,
    })

from django.shortcuts import get_object_or_404

def view_device(request):
    device_id = request.GET.get('device_id')

    # Get Device object or 404 if not found
    device = get_object_or_404(Device, proxmox_vmid=device_id)

    try:
        vm = get_single_vm_info(device.proxmox_vmid, "vbox")
    except Exception as e:
        vm = {"error": str(e)}
        print(f"Error retrieving VM info: {e}")


    device_events = device.events.all().order_by('-timestamp')
    tz = pytz.timezone('Europe/Copenhagen')

    for event in device_events:
        # convert timestamp to desired timezone
        event.local_timestamp = event.timestamp.astimezone(tz)

    context = {
        'vm': vm,
        'device': device,
        'device_events':device_events,
    }
    return render(request, 'device.html', context)

def vms_get_all_info(request):
    try:
        vms_info = get_all_vm_info()
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse(vms_info, safe=False)

def vm_get_all_info(request):
    device_id = request.GET.get('device_id')
    node_name = request.GET.get('node_name')
    try:
        vm_info = get_single_vm_info(device_id, node_name)
    except ResourceException:
        return JsonResponse(
            f"The VM with the device_id {device_id} at the node_name (Proxmox host) {node_name} does not exist",
            safe=False,
            status=404
        )
    return JsonResponse([vm_info], safe=False)

PROMETHEUS_URL = 'http://192.168.59.167:30090/api/v1/query_range'

def query_prometheus_range(promql, range_seconds):
    end = int(datetime.utcnow().timestamp())
    start = end - range_seconds

    params = {
        "query": promql,
        "start": start,
        "end": end,
        "step": "15s"
    }

    response = requests.get(PROMETHEUS_URL, params=params)
    response.raise_for_status()  # Will throw HTTPError if status != 200

    data = response.json()
    if data["status"] == "success" and data["data"]["result"]:
        return data["data"]["result"][0]["values"]
    return []

@require_GET
def cpu_usage(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'avg(irate(node_cpu_seconds_total{{mode="idle",instance="{device.nodeexporterip}:9100"}}[{range_seconds}s]))'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_GET
def ram_usage(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'(avg_over_time(node_memory_MemTotal_bytes{{instance="{device.nodeexporterip}:9100"}}[{range_seconds}s]) - avg_over_time(node_memory_MemAvailable_bytes{{instance="{device.nodeexporterip}:9100"}}[{range_seconds}s])) / 1073741824'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@require_GET
def disk_read_usage(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'sum by(device) (irate(node_disk_read_bytes_total{{instance="{device.nodeexporterip}:9100"}}[{range_seconds}s])) / 1048576'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_GET
def disk_write_usage(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'sum by(device) (irate(node_disk_written_bytes_total{{instance="{device.nodeexporterip}:9100"}}[{range_seconds}s])) / 1048576'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_GET
def network_receive_bytes(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'sum by (instance) (irate(node_network_receive_bytes_total{{instance="{device.nodeexporterip}:9100", device!~"lo"}}[{range_seconds}s]))'
        print(f"The range in seconds is: {range_seconds}")
        values = query_prometheus_range(promql, range_seconds)
        print(f"The promql query is {promql}, {values}")
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_GET
def network_transmit_bytes(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'sum by (instance) (irate(node_network_transmit_bytes_total{{instance="{device.nodeexporterip}:9100", device!~"lo"}}[{range_seconds}s]))'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_GET
def network_receive_packets(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'sum by (instance) (irate(node_network_receive_packets_total{{instance="{device.nodeexporterip}:9100", device!~"lo"}}[{range_seconds}s]))'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_GET
def network_transmit_packets(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'sum by (instance) (irate(node_network_transmit_packets_total{{instance="{device.nodeexporterip}:9100", device!~"lo"}}[{range_seconds}s]))'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_GET
def network_receive_errors(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'sum by (instance) (irate(node_network_receive_errs_total{{instance="{device.nodeexporterip}:9100", device!~"lo"}}[{range_seconds}s]))'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_GET
def network_transmit_errors(request):
    device_id = request.GET.get("device_id")
    range_seconds = int(request.GET.get("range", 300))

    try:
        device = Device.objects.get(proxmox_vmid=device_id)
        promql = f'sum by (instance) (irate(node_network_transmit_errs_total{{instance="{device.nodeexporterip}:9100", device!~"lo"}}[{range_seconds}s]))'
        values = query_prometheus_range(promql, range_seconds)
        return JsonResponse({"results": [{"values": values}]})
    except Device.DoesNotExist:
        return JsonResponse({"error": "Device not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@require_POST
def submit_new_device(request):
    try:
        # Extract POST data
        vm_quantity = int(request.POST.get('vm_quantity', 1))
        base_name = request.POST.get('vm_name', '').strip()
        region = request.POST.get('region')
        os_name = request.POST.get('operating_system')
        cpu_cores = int(request.POST.get('cpu_cores'))
        ram_gb = int(request.POST.get('ram_size'))
        disk_gb = int(request.POST.get('disk_size'))
        availability = float(request.POST.get('availability_sla'))
        software = request.POST.getlist('software')
        connection_type = request.POST.get('connection_type')
        comment = request.POST.get('user_comment', '')
        is_locked = request.POST.get('lock_device') == 'on'

        ram_mb = ram_gb/1024

        if not base_name:
            messages.error(request, "VM name is required.")
            return redirect('/new_device')

        created_devices = []
        for i in range(vm_quantity):
            vm_name = base_name if vm_quantity == 1 else f"{base_name}-{i+1}"

            # Create VM in Proxmox
            try:
                vmid = clone_vm_from_template(base_name, cpu=cpu_cores, ram_mb=ram_mb, disk_gb=disk_gb)
            except Exception as e:
                logging.exception("Failed to create VM on Proxmox")
                messages.error(request, f"Failed to create VM {vm_name}: {str(e)}")
                continue

            # Create corresponding DB object
            device = Device.objects.create(
                name=vm_name,
                region=region,
                operating_system=os_name,
                cpu_cores=cpu_cores,
                ram_gb=ram_gb,
                disk_gb=disk_gb,
                availability_sla=availability,
                software=software,
                connection_type=connection_type,
                comment=comment,
                is_locked=is_locked,
                proxmox_vmid=vmid,
            )

            created_devices.append(device)

        if created_devices:
            messages.success(request, f"Successfully created {len(created_devices)} VM(s).")
        else:
            messages.error(request, "No VMs were created.")

        return redirect('/new_device')

    except Exception as e:
        logging.exception("Unhandled error in submit_new_device")
        messages.error(request, f"Unexpected error: {e}")
        return redirect('/new_device')