from django.http import JsonResponse
from proxmoxer import ProxmoxAPI
from proxmoxer.core import ResourceException
from dotenv import load_dotenv
import os
from django.shortcuts import render
import requests

def view_devices(request):
    try:
        response = requests.get('http://localhost:8000/api/vms/get_all_info')
        response.raise_for_status()  # Raises an HTTPError for bad responses
        vms = response.json()
    except requests.exceptions.RequestException as e:
        # Handle potential errors, such as logging them or providing a user-friendly message
        vms = []
        print(f"An error occurred: {e}")

    # Ensure context is a dictionary
    context = {'vms': vms}
    return render(request, 'devices.html', context)


def view_device(request):
    device_id = request.GET.get('device_id')
    node_name = request.GET.get('node_name')

    try:
        response = requests.get(f'http://vmmanager.local/api/vm/get_all_info?device_id={device_id}&node_name={node_name}')
        response.raise_for_status()  # Raises an HTTPError for bad responses
        vm = response.json()
    except requests.exceptions.RequestException as e:
        # Handle potential errors, such as logging them or providing a user-friendly message
        vm = ["Could not get VM"]
        print(f"An error occurred: {e}")

    # Ensure context is a dictionary
    context = {'vm': vm}

    print(f"The context is: {context=}")
    return render(request, 'device.html', context)



def vms_get_all_info(request):
    load_dotenv()
    proxmox_host = os.getenv("PROXMOX_HOST")
    user = os.getenv("PROXMOX_USER")
    password = os.getenv("PROXMOX_PASSWORD")
    verify_ssl = os.getenv("PROXMOX_VERIFY_SSL", "true").lower() in ("true")


    def get_all_vm_info(proxmox):
        # Retrieve all nodes
        nodes = proxmox.nodes.get()
        vm_info = []

        for node in nodes:
            node_name = node['node']

            # Retrieve all VMs on the current node
            vms = proxmox.nodes(node_name).qemu.get()

            for vm in vms:
                device_id = vm['vmid']
                # Retrieve detailed configuration about the current VM
                vm_config = proxmox.nodes(node_name).qemu(device_id).config.get()
                # Retrieve detailed status about the current VM
                vm_status = proxmox.nodes(node_name).qemu(device_id).status.current.get()
                # Retrieve agent information to get IP addresses
                vm_agent = None
                try:
                    vm_agent = proxmox.nodes(node_name).qemu(device_id).agent.get('network-get-interfaces')
                except ResourceException as e:
                    print(f"Warning: Could not retrieve agent information for VM {device_id} on node {node_name}: {e}")

                vm_disks = proxmox.nodes(node_name).qemu(device_id).config.get()
                vm_snapshots = proxmox.nodes(node_name).qemu(device_id).snapshot.get()

                vm_info.append({
                    'node': node_name,
                    'vmid': device_id,
                    'config': vm_config,
                    'status': vm_status,
                    'agent': vm_agent,
                    'disks': vm_disks,
                    'snapshots': vm_snapshots
                })

        return vm_info

    # Connect to the Proxmox host
    proxmox = ProxmoxAPI(proxmox_host, user=user, password=password, verify_ssl=verify_ssl)

    # Get all VM information
    vms_info = get_all_vm_info(proxmox)

    # Close the connection
    proxmox.logout()

    # Return all VM information as a JSON response
    return JsonResponse(vms_info, safe=False)

def vm_get_all_info(request):
    load_dotenv()
    proxmox_host = os.getenv("PROXMOX_HOST")
    user = os.getenv("PROXMOX_USER")
    password = os.getenv("PROXMOX_PASSWORD")
    verify_ssl = os.getenv("PROXMOX_VERIFY_SSL", "true").lower() in ("true")

    device_id = request.GET.get('device_id')
    node_name = request.GET.get('node_name')

    # Connect to the Proxmox host
    proxmox = ProxmoxAPI(proxmox_host, user=user, password=password, verify_ssl=verify_ssl)

    try:
        # Retrieve detailed configuration about the current VM
        vm_config = proxmox.nodes(node_name).qemu(device_id).config.get()
        # Retrieve detailed status about the current VM
        vm_status = proxmox.nodes(node_name).qemu(device_id).status.current.get()
        # Retrieve agent information to get IP addresses
        vm_agent = None
        try:
            vm_agent = proxmox.nodes(node_name).qemu(device_id).agent.get('network-get-interfaces')
        except ResourceException as e:
            print(f"Warning: Could not retrieve agent information for VM {device_id} on node {node_name}: {e}")

        vm_disks = proxmox.nodes(node_name).qemu(device_id).config.get()
        vm_snapshots = proxmox.nodes(node_name).qemu(device_id).snapshot.get()
    except ResourceException:
        return JsonResponse(f"The VM with the device_id {device_id} at the node_name (Proxmox host) {node_name} does not exist", safe=False)

    vm_info = []

    vm_info.append({
        'node': node_name,
        'vmid': device_id,
        'config': vm_config,
        'status': vm_status,
        'agent': vm_agent,
        'disks': vm_disks,
        'snapshots': vm_snapshots
    })

    return JsonResponse(vm_info, safe=False)