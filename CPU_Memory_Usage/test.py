import Firewall_Info
if "NSa6700" in Firewall_Info.firewall_type:
    firewall_info = Firewall_Info.firewall_type["NSa6700"]
    ip = firewall_info["ip"]
    print(ip)