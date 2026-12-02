import yaml

import crud as ops


def load_devices(path="devices.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)["devices"]


def choose_devices(devices):
    print("\nDevices:")
    for i, d in enumerate(devices, 1):
        print(f"  {i}. {d['name']} ({d['host']})")
    pick = input("Select devices (e.g. 1,2 or 'all'): ").strip().lower()
    if pick == "all":
        return devices
    try:
        return [devices[int(x) - 1] for x in pick.split(",")]
    except (ValueError, IndexError):
        print("Invalid selection.")
        return []


def run_on(devices, action):
    for dev in devices:
        print(f"\n===== {dev['name']} ({dev['host']}) =====")
        conn = ops.connect(dev)
        if not conn:
            continue
        try:
            action(conn, dev)
        except Exception as e:
            print(f"[{dev['name']}] ERROR during operation: {e}")
        finally:
            conn.disconnect()


def confirm(msg):
    return input(f"{msg} (yes/no): ").strip().lower() == "yes"


def create_menu(devices):
    print("\nCREATE: 1) Loopback  2) VLAN  3) Static route  4) User")
    c = input("Choose: ").strip()
    if c == "1":
        n, ip, m = input("Loopback #: "), input("IP: "), input("Mask: ")
        run_on(devices, lambda cn, d: ops.create_loopback(cn, n, ip, m))
    elif c == "2":
        v, nm = input("VLAN ID: "), input("VLAN name: ")
        run_on(devices, lambda cn, d: ops.create_vlan(cn, v, nm))
    elif c == "3":
        net, m, nh = input("Network: "), input("Mask: "), input("Next hop: ")
        run_on(devices, lambda cn, d: ops.create_static_route(cn, net, m, nh))
    elif c == "4":
        u, p = input("Username: "), input("Password: ")
        run_on(devices, lambda cn, d: ops.create_user(cn, u, p))


def read_menu(devices):
    print("\nREAD: 1) Interfaces  2) Routing table  3) VLANs  4) Backup config")
    c = input("Choose: ").strip()
    if c == "1":
        run_on(devices, lambda cn, d: ops.show_interfaces(cn))
    elif c == "2":
        run_on(devices, lambda cn, d: ops.show_routes(cn))
    elif c == "3":
        run_on(devices, lambda cn, d: ops.show_vlans(cn))
    elif c == "4":
        run_on(devices, lambda cn, d: ops.backup_config(cn, d["name"]))


def update_menu(devices):
    print("\nUPDATE: 1) Interface IP  2) Description  3) Shut/No shut  4) OSPF router-id")
    c = input("Choose: ").strip()
    if c == "1":
        i, ip, m = input("Interface: "), input("New IP: "), input("Mask: ")
        run_on(devices, lambda cn, d: ops.update_interface_ip(cn, i, ip, m))
    elif c == "2":
        i, desc = input("Interface: "), input("Description: ")
        run_on(devices, lambda cn, d: ops.update_description(cn, i, desc))
    elif c == "3":
        i = input("Interface: ")
        up = input("up or down? ").strip().lower() == "up"
        run_on(devices, lambda cn, d: ops.set_interface_state(cn, i, up))
    elif c == "4":
        p, rid = input("OSPF process ID: "), input("Router-ID: ")
        run_on(devices, lambda cn, d: ops.update_ospf_router_id(cn, p, rid))


def delete_menu(devices):
    print("\nDELETE: 1) Loopback  2) VLAN  3) Static route  4) User")
    c = input("Choose: ").strip()
    if c == "1":
        n = input("Loopback #: ")
        if confirm(f"Delete Loopback{n} on selected devices?"):
            run_on(devices, lambda cn, d: ops.delete_loopback(cn, n))
    elif c == "2":
        v = input("VLAN ID: ")
        if confirm(f"Delete VLAN {v} on selected devices?"):
            run_on(devices, lambda cn, d: ops.delete_vlan(cn, v))
    elif c == "3":
        net, m, nh = input("Network: "), input("Mask: "), input("Next hop: ")
        if confirm("Delete this static route?"):
            run_on(devices, lambda cn, d: ops.delete_static_route(cn, net, m, nh))
    elif c == "4":
        u = input("Username to remove: ")
        if confirm(f"Delete user {u}?"):
            run_on(devices, lambda cn, d: ops.delete_user(cn, u))


def main():
    try:
        devices = load_devices()
    except (FileNotFoundError, KeyError, yaml.YAMLError) as e:
        print(f"Could not load devices.yaml: {e}")
        return
    selected = choose_devices(devices)
    menus = {"1": create_menu, "2": read_menu, "3": update_menu, "4": delete_menu}
    while True:
        print("\n=== Network Automation (CRUD) ===")
        print("1) Create  2) Read  3) Update  4) Delete  5) Change devices  0) Exit")
        c = input("Choose: ").strip()
        if c == "0":
            break
        if c == "5":
            selected = choose_devices(devices)
        elif c in menus:
            if selected:
                menus[c](selected)
            else:
                print("No devices selected.")


if __name__ == "__main__":
    main()