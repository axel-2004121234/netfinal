import os
from datetime import datetime

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)


def connect(device):
    params = {k: v for k, v in device.items() if k != "name"}
    name = device.get("name", params.get("host"))
    try:
        conn = ConnectHandler(**params)
        if params.get("secret"):
            conn.enable()
        return conn
    except NetmikoTimeoutException:
        print(f"[{name}] ERROR: connection timed out ({params.get('host')})")
    except NetmikoAuthenticationException:
        print(f"[{name}] ERROR: authentication failed")
    except Exception as e:
        print(f"[{name}] ERROR: {e}")
    return None


def _push(conn, commands, verify_cmd):
    print(conn.send_config_set(commands))
    print(conn.save_config())
    print(f"--- Verification: {verify_cmd} ---")
    print(conn.send_command(verify_cmd))


def create_loopback(conn, num, ip, mask):
    _push(conn,
          [f"interface Loopback{num}", f"ip address {ip} {mask}", "no shutdown"],
          f"show ip interface brief | include Loopback{num}")


def create_vlan(conn, vlan_id, name):
    _push(conn, [f"vlan {vlan_id}", f"name {name}"],
          f"show vlan brief | include {vlan_id}")


def create_static_route(conn, network, mask, next_hop):
    _push(conn, [f"ip route {network} {mask} {next_hop}"],
          "show ip route static")


def create_user(conn, username, password, privilege=15):
    _push(conn,
          [f"username {username} privilege {privilege} secret {password}"],
          f"show running-config | include username {username}")


def show_interfaces(conn):
    print(conn.send_command("show ip interface brief"))


def show_routes(conn):
    print(conn.send_command("show ip route"))


def show_vlans(conn):
    print(conn.send_command("show vlan brief"))


def backup_config(conn, hostname):
    os.makedirs("backups", exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join("backups", f"{hostname}_{stamp}.txt")
    with open(path, "w") as f:
        f.write(conn.send_command("show running-config"))
    print(f"Backup saved: {path}")


def update_interface_ip(conn, intf, ip, mask):
    _push(conn, [f"interface {intf}", f"ip address {ip} {mask}"],
          f"show ip interface brief | include {intf}")


def update_description(conn, intf, desc):
    _push(conn, [f"interface {intf}", f"description {desc}"],
          f"show interfaces {intf} | include Description")


def set_interface_state(conn, intf, up=True):
    cmd = "no shutdown" if up else "shutdown"
    _push(conn, [f"interface {intf}", cmd],
          f"show ip interface brief | include {intf}")


def update_ospf_router_id(conn, process, router_id):
    _push(conn, [f"router ospf {process}", f"router-id {router_id}"],
          "show ip protocols | include Router ID")
    print("Run 'clear ip ospf process' on the device to apply the new ID.")


def delete_loopback(conn, num):
    _push(conn, [f"no interface Loopback{num}"],
          "show ip interface brief | include Loopback")


def delete_vlan(conn, vlan_id):
    _push(conn, [f"no vlan {vlan_id}"], "show vlan brief")


def delete_static_route(conn, network, mask, next_hop):
    _push(conn, [f"no ip route {network} {mask} {next_hop}"],
          "show running-config | include ip route")


def delete_user(conn, username):
    _push(conn, [f"no username {username}"],
          "show running-config | include username")