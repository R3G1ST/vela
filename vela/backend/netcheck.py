"""Сетевая диагностика: интерфейсы, ARP, доступность консоли."""
from __future__ import annotations

import socket
import subprocess
from typing import Any


def local_interfaces() -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    try:
        output = subprocess.run(["ifconfig"], capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.SubprocessError):
        return result
    current = ""
    for line in output.splitlines():
        if line and not line[0].isspace():
            current = line.split(":")[0]
        elif "inet " in line:
            parts = line.split()
            entry = {"name": current, "inet": ""}
            for i, part in enumerate(parts):
                if part == "inet" and i + 1 < len(parts):
                    entry["inet"] = parts[i + 1]
                if part == "broadcast" and i + 1 < len(parts):
                    entry["broadcast"] = parts[i + 1]
            if entry["inet"]:
                result.append(entry)
    return result


def arp_table() -> list[str]:
    try:
        output = subprocess.run(["arp", "-an"], capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [line.strip() for line in output.splitlines() if "at" in line]


def tcp_probe(host: str, port: int = 9295, timeout: float = 0.5) -> bool:
    if not host:
        return False
    sock = socket.socket()
    sock.settimeout(timeout)
    try:
        return sock.connect_ex((host, port)) == 0
    finally:
        sock.close()


def build_report(consoles: Any) -> str:
    lines = ["Диагностика сети", ""]

    interfaces = local_interfaces()
    if interfaces:
        lines.append("Интерфейсы:")
        for item in interfaces:
            suffix = f", broadcast {item['broadcast']}" if item.get("broadcast") else ""
            lines.append(f"  {item['name']}: {item['inet']}{suffix}")
    else:
        lines.append("Интерфейсы: не удалось получить")
    lines.append("")

    arp = arp_table()
    lines.append(f"ARP-записей: {len(arp)}")
    for line in arp[:15]:
        lines.append(f"  {line}")
    lines.append("")

    if getattr(consoles, "count", 0) == 0:
        lines.append("Консолей в Vela нет.")
    else:
        lines.append("Консоли:")
        for row in range(consoles.count):
            item = consoles.at(row)
            if item is None:
                continue
            mac = (item.mac or "").lower()
            mac_seen = bool(mac) and any(mac.replace(":", "") in line.replace(":", "").lower() for line in arp)
            reachable = tcp_probe(item.address) if item.address else False
            lines.append(f"  {item.name}: IP {item.address or '—'}, MAC {mac or '—'}")
            lines.append(f"    MAC в ARP: {'да' if mac_seen else 'нет'}")
            if item.address:
                lines.append(f"    Порт 9295: {'открыт' if reachable else 'недоступен'}")
    lines.append("")
    lines.append("Если MAC не в ARP и порт недоступен:")
    lines.append("  • консоль выключена или в спящем режиме без сети;")
    lines.append("  • Vela не имеет разрешения «Локальная сеть» в macOS;")
    lines.append("  • устройства в разных сетях или включена изоляция клиентов.")
    return "\n".join(lines)
