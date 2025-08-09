# delete_vm.py
import time
from proxmox_connector import proxmox  # assumes you already have this connector

def delete_vm_by_id(vmid):
    try:
        # Step 1: Stop the VM
        print(f"Stopping VM {vmid}...")
        proxmox.nodes("Dell-Prox-Lab").qemu(vmid).status.stop.post()

        # Step 2: Wait for the VM to fully stop
        for _ in range(30):  # Wait up to 30 seconds
            status = proxmox.nodes("Dell-Prox-Lab").qemu(vmid).status.current.get()
            if status.get("status") == "stopped":
                break
            time.sleep(1)
        else:
            raise Exception(f"VM {vmid} did not stop in time.")

        # Step 3: Delete the VM
        print(f"Deleting VM {vmid}...")
        proxmox.nodes("Dell-Prox-Lab").qemu(vmid).delete()
        return {"status": f"VM {vmid} successfully stopped and deleted"}

    except Exception as e:
        print(f"Error deleting VM {vmid}: {e}")
        return {"error": str(e)}
