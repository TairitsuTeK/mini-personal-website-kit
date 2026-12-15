
import re
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOCAL_SERVICE_URL = "http://127.0.0.1:8000"
TUNNEL_PATTERN = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")


def start_tunnel():
    
    try:
        proc = subprocess.Popen(
            ["cloudflared", "tunnel", "--url", LOCAL_SERVICE_URL],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        print("[ERROR] 未找到 cloudflared，请先安装并加入 PATH。")
        return None, None

    assert proc.stdout is not None
    for line in iter(proc.stdout.readline, ""):
        print(line.rstrip())
        match = TUNNEL_PATTERN.search(line)
        if match:
            return match.group(0), proc
    return None, proc


def main():
    print(f"[INFO] 本地服务: {LOCAL_SERVICE_URL}")
    tunnel_url, tunnel_proc = start_tunnel()
    if tunnel_url:
        print(f"[INFO] 公网地址: {tunnel_url}")
        print("[INFO] 对外访问请使用该 HTTPS 地址（非 DEBUG 模式下 Cookie 带 Secure 标记）。")
    else:
        print("[WARN] 未获取到 trycloudflare 域名，仅启动本地服务。")

    server = subprocess.Popen(
        [
            sys.executable, "-m", "uvicorn", "main:app", "--reload",
            "--host", "127.0.0.1", "--port", "8000",
        ],
        cwd=str(BASE_DIR),
    )
    try:
        server.wait()
    except KeyboardInterrupt:
        print("[INFO] 正在停止服务...")
    finally:
        if server.poll() is None:
            server.terminate()
        if tunnel_proc is not None and tunnel_proc.poll() is None:
            tunnel_proc.terminate()


if __name__ == "__main__":
    main()
