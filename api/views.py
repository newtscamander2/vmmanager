from django.shortcuts import render
from django.http import JsonResponse
from proxmoxer.core import ResourceException
from .proxmox_utils import get_all_vm_info, get_single_vm_info
import requests
import time
from datetime import datetime, timedelta

def view_devices(request):
    try:
        vms = get_all_vm_info()
    except Exception as e:
        vms = []
        print(f"Error retrieving VMs: {e}")

    context = {'vms': vms}
    return render(request, 'devices.html', context)

def view_device(request):
    device_id = request.GET.get('device_id')
    node_name = request.GET.get('node_name')

    try:
        vm = get_single_vm_info(device_id, node_name)
    except Exception as e:
        vm = {"error": str(e)}
        print(f"Error retrieving VM info: {e}")

    context = {'vm': vm}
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

PROMETHEUS_URL = 'http://192.168.59.131:30090/api/v1/query_range'  # your Prometheus server URL

import requests
from django.http import JsonResponse
from django.views.decorators.http import require_GET

# Utility function to query Prometheus with a range query (last 5 minutes, 15s step)
def query_prometheus_range(query):
    end = int(datetime.utcnow().timestamp())
    start = int((datetime.utcnow() - timedelta(minutes=5)).timestamp())
    params = {
        "query": query,
        "start": start,
        "end": end,
        "step": "15s"
    }
    response = requests.get(PROMETHEUS_URL, params=params)
    response.raise_for_status()
    data = response.json()
    if data["status"] == "success" and data["data"]["result"]:
        return data["data"]["result"][0]["values"]
    return []

@require_GET
def cpu_usage(request):
    # Example metric: node_cpu_seconds_total with mode="idle" -> we invert idle to get usage
    # Prometheus query to get CPU idle ratio averaged over all CPUs
    query = '1 - avg(rate(node_cpu_seconds_total{mode="idle"}[5m]))'
    values = query_prometheus_range(query)
    return JsonResponse({"results": [{"values": values}]})

@require_GET
def ram_usage(request):
    # Calculate RAM usage percentage: (total - free - buffers - cached) / total
    query = '1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)'
    values = query_prometheus_range(query)
    return JsonResponse({"results": [{"values": values}]})

@require_GET
def disk_used(request):
    # Disk used bytes, e.g. node_filesystem_size_bytes - node_filesystem_free_bytes for root mount point
    query = 'node_filesystem_size_bytes{mountpoint="/"} - node_filesystem_free_bytes{mountpoint="/"}'
    values = query_prometheus_range(query)
    # Convert bytes to GB
    values_gb = [[ts, str(float(val)/1e9)] for ts, val in values]
    return JsonResponse({"results": [{"values": values_gb}]})

@require_GET
def disk_free(request):
    query = 'node_filesystem_free_bytes{mountpoint="/"}'
    values = query_prometheus_range(query)
    # Convert bytes to GB
    values_gb = [[ts, str(float(val)/1e9)] for ts, val in values]
    return JsonResponse({"results": [{"values": values_gb}]})

@require_GET
def network_in(request):
    # Rate of bytes received on interface (e.g., eth0)
    query = 'rate(node_network_receive_bytes_total{device="eth0"}[5m])'
    values = query_prometheus_range(query)
    return JsonResponse({"results": [{"values": values}]})

@require_GET
def network_out(request):
    # Rate of bytes transmitted on interface
    query = 'rate(node_network_transmit_bytes_total{device="eth0"}[5m])'
    values = query_prometheus_range(query)
    return JsonResponse({"results": [{"values": values}]})

@require_GET
def uptime(request):
    # node_time_seconds - node_boot_time_seconds gives uptime in seconds
    query = 'node_time_seconds - node_boot_time_seconds'
    values = query_prometheus_range(query)
    return JsonResponse({"results": [{"values": values}]})
