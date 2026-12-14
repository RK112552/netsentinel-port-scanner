import ipaddress
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed


COMMON_SERVICES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
    3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 6379: "Redis",
    8080: "HTTP Alternate", 8443: "HTTPS Alternate",
}


def normalize_target(target):
    target = (target or "").strip().lower()
    if not target:
        raise ValueError("Target is required.")
    if any(character.isspace() for character in target):
        raise ValueError("Target must not contain whitespace.")
    return target


def is_authorized_target(target, authorized_targets):
    target = normalize_target(target)
    allowed = {item.strip().lower() for item in authorized_targets if item.strip()}
    if target not in allowed:
        return False

    if target == "localhost":
        return True

    try:
        ip = ipaddress.ip_address(target)
        return ip.is_loopback or ip.is_private
    except ValueError:
        try:
            addresses = {item[4][0] for item in socket.getaddrinfo(target, None)}
            return bool(addresses) and all(
                (ipaddress.ip_address(address).is_loopback or ipaddress.ip_address(address).is_private)
                for address in addresses
            )
        except (socket.gaierror, ValueError):
            return False


def parse_ports(port_text):
    port_text = (port_text or "").strip()
    if not port_text:
        raise ValueError("Enter at least one port.")

    ports = set()
    for part in port_text.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            start_text, end_text = part.split('-', 1)
            start, end = int(start_text), int(end_text)
            if start > end:
                raise ValueError("Port range start must not exceed range end.")
            ports.update(range(start, end + 1))
        else:
            ports.add(int(part))

    if not ports:
        raise ValueError("Enter at least one valid port.")
    if len(ports) > 200:
        raise ValueError("A maximum of 200 unique ports may be scanned at once.")
    if any(port < 1 or port > 65535 for port in ports):
        raise ValueError("Ports must be between 1 and 65535.")
    return sorted(ports)


def check_port(target, port, timeout=0.35):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as connection:
            connection.settimeout(timeout)
            code = connection.connect_ex((target, port))
            if code == 0:
                status = "Open"
            else:
                status = "Closed"
    except socket.timeout:
        status = "Unknown"
    except (socket.gaierror, OSError):
        status = "Unknown"

    return {
        "port_number": port,
        "protocol": "TCP",
        "service_name": COMMON_SERVICES.get(port, "Unknown"),
        "status": status,
    }


def scan_ports(target, ports, timeout=0.35):
    target = normalize_target(target)
    results = []
    with ThreadPoolExecutor(max_workers=min(50, len(ports))) as executor:
        futures = {executor.submit(check_port, target, port, timeout): port for port in ports}
        for future in as_completed(futures):
            try:
                results.append(future.result())
            except Exception:
                port = futures[future]
                results.append({
                    "port_number": port,
                    "protocol": "TCP",
                    "service_name": COMMON_SERVICES.get(port, "Unknown"),
                    "status": "Unknown",
                })
    return sorted(results, key=lambda item: item["port_number"])
