from proxmoxer import ProxmoxAPI
import time

# Connect to Proxmox
proxmox = ProxmoxAPI(
    host="10.10.10.3",
    user="root@pam",
    password="capi309@sait",
    verify_ssl=False,  # <-- COMMA here
    timeout=30         # <-- this increases API wait time
)

def wait_for_task_completion(node, upid, timeout=600):
    print(f"Waiting for task {upid} to complete...")
    for _ in range(timeout):
        task_status = proxmox.nodes(node).tasks(upid).status.get()
        if task_status.get("status") == "stopped":
            exitstatus = task_status.get("exitstatus")
            if exitstatus == "OK":
                print("Task completed successfully.")
                return
            else:
                raise Exception(f"Task failed: {exitstatus}")
        time.sleep(1)
    raise TimeoutError(f"Task {upid} did not complete in {timeout} seconds")

def clone_vm(node, template_id, new_id, new_name, storage="vm-templates", net0=None):
    print(f"Cloning VM from template {template_id} to new VM {new_id} on node {node}...")

    # Prepare cloning parameters
    params = {
        "newid": new_id,
        "name": new_name,
        "full": '1',
        "target": node,
        "storage": storage
    }

    if net0:
        params["net0"] = net0

    # Step 1: Clone the VM
    upid = proxmox.nodes(node).qemu(template_id).clone.post(**params)
    print(f"Clone initiated with UPID: {upid}")

    # Step 2: Wait for clone task to complete
    wait_for_task_completion(node, upid)

    # Step 3: Start the cloned VM
    print(f"Starting VM ID {new_id} on node {node}...")
    proxmox.nodes(node).qemu(new_id).status.start.post()

    return {"vmid": new_id, "name": new_name}
