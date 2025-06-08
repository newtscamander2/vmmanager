from django.http import JsonResponse
from proxmoxer import ProxmoxAPI
from proxmoxer.core import ResourceException
from dotenv import load_dotenv
import os

def vms_get_all_info(request):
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