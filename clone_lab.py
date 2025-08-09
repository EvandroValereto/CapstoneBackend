import threading
import time
from datetime import datetime
from proxmox_connector import proxmox, clone_vm
from mappings import lab_mappings

def get_next_vm_id(start=3000):
    existing_ids = [int(vm['vmid']) for vm in proxmox.nodes("Dell-Prox-Lab").qemu.get()]
    next_id = start
    while next_id in existing_ids:
        next_id += 1
    return next_id

def clone_and_start_vm(template_id, new_id, base_name, results):
    node = "Dell-Prox-Lab"
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    new_name = f"{base_name}-{timestamp}"

    try:
        print(f"Cloning VM from template {template_id} to new VM {new_id} on node {node}...")
        clone_vm(
            node=node,
            template_id=template_id,
            new_id=new_id,
            new_name=new_name,
            storage="vm-templates"
        )
        print("Clone completed successfully.")

        # Power off the VM to safely change NIC
        proxmox.nodes(node).qemu(new_id).status.stop.post()
        time.sleep(2)

        # Delete net0 (original adapter)
        proxmox.nodes(node).qemu(new_id).config.set(delete="net0")
        time.sleep(2)

        # Add net0 with VLAN tag
        proxmox.nodes(node).qemu(new_id).config.set(
            net0="virtio,bridge=vmbr0,tag=20"
        )
        print(f"Set VLAN tag 20 on net0 for VM {new_id}")



        # Start the VM
        proxmox.nodes(node).qemu(new_id).status.start.post()
        time.sleep(2)

        # Get VNC URL
        vnc_data = proxmox.nodes(node).qemu(new_id).vncproxy.post()
        url = (
  	    f"https://10.10.10.3:8006/?console=kvm"
            f"&novnc=1&vmid={new_id}&node={node}&resize=scale"
            f"&path=/api2/json/nodes/{node}/qemu/{new_id}/vncwebsocket"
            f"&vncticket={vnc_data['ticket']}"
        )

        results.append({
            "name": new_name,
            "vmid": new_id,
            "url": url
        })

    except Exception as e:
        print(f"❌ Error cloning or configuring VM {new_id}: {e}")

def launch_lab_by_key(lab_key):
    if lab_key not in lab_mappings:
        return {"error": "Invalid lab key"}

    template_ids = lab_mappings[lab_key]["template_ids"]
    results = []

    if lab_key.startswith("windows"):
        for i, template_id in enumerate(template_ids):
            new_id = get_next_vm_id()
            base_name = f"{lab_key}-vm{i+1}"
            clone_and_start_vm(template_id, new_id, base_name, results)
            time.sleep(10)
    else:
        threads = []
        for i, template_id in enumerate(template_ids):
            new_id = get_next_vm_id()
            base_name = f"{lab_key}-vm{i+1}"
            t = threading.Thread(target=clone_and_start_vm, args=(template_id, new_id, base_name, results))
            threads.append(t)
            t.start()
            time.sleep(5)

        for t in threads:
            t.join(timeout=1800)

    return {"launched": results} if results else {"error": "VM launch failed"}
