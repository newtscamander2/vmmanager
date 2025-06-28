# proxmox_utils.py
from proxmoxer import ProxmoxAPI
from proxmoxer.core import ResourceException
from dotenv import load_dotenv
import os
import time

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

from proxmoxer import ProxmoxAPI, ResourceException

def get_next_vmid(proxmox=None):
    if not proxmox:
        proxmox = connect_to_proxmox()

    used_ids = set()
    for node in proxmox.nodes.get():
        for vm in proxmox.nodes(node['node']).qemu.get():
            used_ids.add(int(vm['vmid']))

    next_id = 1000
    while next_id in used_ids:
        next_id += 1

    print(f"The NEXT ID is: {next_id}")
    return next_id

import time

def wait_for_task(proxmox, node, upid, timeout=60):
    for _ in range(timeout):
        status = proxmox.nodes(node).tasks(upid).status.get()
        if status.get('status') == 'stopped':
            return
        time.sleep(1)
    raise TimeoutError(f"Timeout waiting for task {upid}")

def clone_vm_from_template(name, cpu, ram_mb, disk_gb, template_vmid=100):
    proxmox = connect_to_proxmox()
    vmid = get_next_vmid(proxmox)
    proxmox_host = "vbox"

    # Step 1: Clone the template and get UPID
    clone_task = proxmox.nodes(proxmox_host).qemu(template_vmid).clone.create(
        newid=vmid,
        name=name,
        full=1  # Full clone
    )

    # Wait until clone task is finished (VM unlocked)
    wait_for_task(proxmox, proxmox_host, clone_task)

    # Step 2: Apply the configuration once unlocked
    proxmox.nodes(proxmox_host).qemu(vmid).config.set(
        cores=cpu,
        memory=ram_mb,
        scsihw='virtio-scsi-pci',
        net0='virtio,bridge=vmbr0',
        agent=1
    )

    # Step 3: Resize disk
    try:
        proxmox.nodes(proxmox_host).qemu(vmid).resize.post(
            disk='scsi0',
            size=f'+{disk_gb}G'
        )
    except Exception as e:
        print(f"[Warning] Disk resize failed: {e}")

    return vmid
