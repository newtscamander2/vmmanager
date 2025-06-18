# proxmox_utils.py
from proxmoxer import ProxmoxAPI
from proxmoxer.core import ResourceException
from dotenv import load_dotenv
import os

def connect_to_proxmox():
    load_dotenv()
    proxmox_host = os.getenv("PROXMOX_HOST")
    user = os.getenv("PROXMOX_USER")
    password = os.getenv("PROXMOX_PASSWORD")
    verify_ssl = os.getenv("PROXMOX_VERIFY_SSL", "true").lower() in ("true",)

    return ProxmoxAPI(proxmox_host, user=user, password=password, verify_ssl=verify_ssl)

def get_all_vm_info():
    proxmox = connect_to_proxmox()
    nodes = proxmox.nodes.get()
    vm_info = []

    for node in nodes:
        node_name = node['node']
        vms = proxmox.nodes(node_name).qemu.get()

        for vm in vms:
            device_id = vm['vmid']
            try:
                vm_config = proxmox.nodes(node_name).qemu(device_id).config.get()
                vm_status = proxmox.nodes(node_name).qemu(device_id).status.current.get()
                vm_agent = None
                try:
                    vm_agent = proxmox.nodes(node_name).qemu(device_id).agent.get('network-get-interfaces')
                except ResourceException:
                    pass
                vm_disks = vm_config  # already fetched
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
            except ResourceException as e:
                print(f"Could not fetch data for VM {device_id} on {node_name}: {e}")

    return vm_info

def get_single_vm_info(device_id, node_name):
    proxmox = connect_to_proxmox()
    try:
        vm_config = proxmox.nodes(node_name).qemu(device_id).config.get()
        vm_status = proxmox.nodes(node_name).qemu(device_id).status.current.get()
        vm_agent = None
        try:
            vm_agent = proxmox.nodes(node_name).qemu(device_id).agent.get('network-get-interfaces')
        except ResourceException:
            pass
        vm_disks = vm_config
        vm_snapshots = proxmox.nodes(node_name).qemu(device_id).snapshot.get()

        return {
            'node': node_name,
            'vmid': device_id,
            'config': vm_config,
            'status': vm_status,
            'agent': vm_agent,
            'disks': vm_disks,
            'snapshots': vm_snapshots
        }
    except ResourceException as e:
        raise e
