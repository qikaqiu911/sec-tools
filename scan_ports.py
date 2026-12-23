#!/usr/bin/env python3
"""多线程端口扫描器（支持 JSON 导出）

用法:
    python3 scan_ports.py <host> [start_port] [end_port] [-o result.json]
    python3 scan_ports.py 192.168.159.129 1 1000 -o ports.json
"""
import argparse
import json
import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime


def scan_port(host, port, timeout=0.5):
    """端口开放返回 True，否则 False"""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except (OSError, socket.timeout):
        return False


def main():
    ap = argparse.ArgumentParser(description="多线程 TCP 端口扫描器")
    ap.add_argument("host", nargs="?", default="192.168.159.129", help="目标 IP 或域名")
    ap.add_argument("start", nargs="?", type=int, default=1, help="起始端口")
    ap.add_argument("end", nargs="?", type=int, default=1000, help="结束端口")
    ap.add_argument("-o", "--json", dest="json_out", help="结果导出为 JSON 文件")
    ap.add_argument("-t", "--workers", type=int, default=200, help="并发线程数，默认 200")
    args = ap.parse_args()

    t0 = time.time()
    open_ports = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = {ex.submit(scan_port, args.host, p): p for p in range(args.start, args.end + 1)}
        for f in as_completed(futures):
            if f.result():
                port = futures[f]
                open_ports.append(port)
                print("[+] {}:{} open".format(args.host, port))

    open_ports.sort()
    elapsed = round(time.time() - t0, 2)
    total = args.end - args.start + 1
    print("\n[*] 扫描完成: {} 个端口, 开放 {} 个, 用时 {:.2f}s".format(total, len(open_ports), elapsed))

    if args.json_out:
        record = {
            "target": args.host,
            "port_range": [args.start, args.end],
            "open_ports": open_ports,
            "total_scanned": total,
            "elapsed_sec": elapsed,
            "workers": args.workers,
            "scanned_at": datetime.now().isoformat(timespec="seconds"),
        }
        with open(args.json_out, "w", encoding="utf-8") as fp:
            json.dump(record, fp, indent=2, ensure_ascii=False)
        print("[*] JSON 已导出: {}".format(args.json_out))


if __name__ == "__main__":
    main()
