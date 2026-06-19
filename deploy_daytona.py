"""
FoxSMP PreGen - Daytona Python SDK
====================================
Script tự động:
1. Tạo sandbox Daytona
2. Upload toàn bộ config PreGen
3. Tải server.jar (Leaves) vào sandbox
4. Khởi động server và chạy Chunky

Yêu cầu:
  pip install daytona-sdk

Cách dùng:
  python deploy_daytona.py
"""

import os
import time
from pathlib import Path
from daytona import Daytona, CreateSandboxParams

# ──────────────────────────────────────────
#  CẤU HÌNH - Chỉnh sửa trước khi chạy
# ──────────────────────────────────────────

# API key từ https://app.daytona.io → Settings → API Keys
DAYTONA_API_KEY = "dtn_5c7253cb0d759f55fdab56d2f1ceb59357e7132333e5e860db05436745ddd03b"

# Link download Leaves 26.1.2 - lấy từ https://leavesmc.org/
LEAVES_DOWNLOAD_URL = (
    "https://api.leavesmc.org/v2/projects/leaves/versions/1.21.4/builds/latest"
    "/downloads/leaves-1.21.4.jar"
)

# Bán kính gen (blocks) - 5000 = 10km x 10km
CHUNKY_RADIUS = 5000

# RAM cho sandbox (GB) - đổi trong start.sh nếu sandbox có nhiều RAM
SANDBOX_RAM_GB = 4

# Folder PreGen trên máy của bạn
PREGEN_DIR = Path(__file__).parent

# ──────────────────────────────────────────
#  DANH SÁCH FILE CẦN UPLOAD
# ──────────────────────────────────────────

FILES_TO_UPLOAD = [
    "eula.txt",
    "start.sh",
    "server.properties",
    "bukkit.yml",
    "spigot.yml",
    "config/paper-global.yml",
    "config/paper-world-defaults.yml",
    "plugins/Chunky.jar",
    "server.jar",   # ← upload trực tiếp từ máy
]

# ──────────────────────────────────────────
#  MAIN SCRIPT
# ──────────────────────────────────────────

def upload_files(sandbox):
    """Upload tất cả config files lên sandbox."""
    print("\n📁 Uploading config files...")

    for relative_path in FILES_TO_UPLOAD:
        local_path = PREGEN_DIR / relative_path
        remote_path = f"/home/user/pregen/{relative_path}"

        if not local_path.exists():
            print(f"  ⚠️  Bỏ qua (không tìm thấy): {relative_path}")
            continue

        # Tạo thư mục cha nếu cần
        remote_dir = "/".join(remote_path.split("/")[:-1])
        sandbox.process.exec(f"mkdir -p {remote_dir}")

        # Upload file
        content = local_path.read_bytes()
        sandbox.fs.upload_file(content, remote_path)
        print(f"  ✅ {relative_path}")

    print("✅ Upload xong!")


def check_server_jar():
    """Kiểm tra server.jar tồn tại trong folder PreGen."""
    jar_path = PREGEN_DIR / "server.jar"
    if not jar_path.exists():
        raise FileNotFoundError(
            "❌ Không tìm thấy server.jar trong folder PreGen!\n"
            f"   Hãy copy file vào: {jar_path}"
        )
    size_mb = jar_path.stat().st_size / 1024 / 1024
    print(f"  ✅ server.jar tìm thấy ({size_mb:.1f} MB)")


def start_server(sandbox):
    """Cấp quyền và khởi động Minecraft server."""
    print("\n🚀 Starting Minecraft server...")

    # Cấp quyền execute
    sandbox.process.exec("chmod +x /home/user/pregen/start.sh")

    # Kiểm tra Java
    java_check = sandbox.process.exec("java -version 2>&1 | head -1")
    print(f"  Java: {java_check.result.strip()}")

    # Khởi động server trong background
    sandbox.process.exec(
        "cd /home/user/pregen && nohup ./start.sh > server.log 2>&1 &"
    )

    print("  ⏳ Chờ server khởi động (30 giây)...")
    time.sleep(30)

    # Kiểm tra server đã chạy chưa
    check = sandbox.process.exec(
        "grep -c 'Done' /home/user/pregen/server.log 2>/dev/null || echo 0"
    )

    if check.result.strip() == "0":
        print("  ⏳ Server vẫn đang load, chờ thêm 30 giây...")
        time.sleep(30)

    # Hiển thị log cuối
    log = sandbox.process.exec("tail -20 /home/user/pregen/server.log")
    print(f"\n📋 Server log:\n{log.result}")


def run_chunky(sandbox):
    """Gửi lệnh Chunky vào server console để bắt đầu gen."""
    print(f"\n🗺️  Starting Chunky (radius: {CHUNKY_RADIUS} blocks)...")

    # Gửi lệnh qua stdin của server (dùng screen hoặc mcrcon)
    # Cách đơn giản: dùng tmux/screen
    commands = [
        f"screen -S mcserver -X stuff 'chunky world world\\n'",
        f"screen -S mcserver -X stuff 'chunky radius {CHUNKY_RADIUS}\\n'",
        f"screen -S mcserver -X stuff 'chunky shape square\\n'",
        f"screen -S mcserver -X stuff 'chunky start\\n'",
    ]

    # Khởi động lại với screen
    sandbox.process.exec("pkill -f 'java.*server.jar' 2>/dev/null; sleep 2")
    sandbox.process.exec(
        "cd /home/user/pregen && screen -dmS mcserver ./start.sh"
    )

    print("  ⏳ Chờ server khởi động với screen (40 giây)...")
    time.sleep(40)

    # Chạy Chunky
    for cmd in commands:
        sandbox.process.exec(cmd)
        time.sleep(1)

    print("  ✅ Chunky đã bắt đầu gen!")
    print(f"\n📊 Theo dõi tiến độ:")
    print("  → Xem log: screen -r mcserver")
    print("  → Xem progress: screen -S mcserver -X stuff 'chunky progress\\n'")


def check_progress(sandbox):
    """Kiểm tra tiến độ gen."""
    result = sandbox.process.exec(
        "screen -S mcserver -X stuff 'chunky progress\\n' && sleep 2 && "
        "tail -5 /home/user/pregen/server.log"
    )
    print(f"\n📊 Progress:\n{result.result}")


def download_world(sandbox):
    """Nén và tải world về."""
    print("\n📦 Compressing world...")

    result = sandbox.process.exec(
        "cd /home/user/pregen && tar -czf /tmp/world.tar.gz world/"
    )

    if result.exit_code != 0:
        print(f"  ❌ Lỗi nén: {result.result}")
        return

    print("  ✅ Đã nén xong!")

    # Download về máy
    print("  ⬇️  Downloading world.tar.gz...")
    world_bytes = sandbox.fs.download_file("/tmp/world.tar.gz")

    output_path = PREGEN_DIR / "world.tar.gz"
    output_path.write_bytes(world_bytes)

    size_mb = len(world_bytes) / 1024 / 1024
    print(f"  ✅ Đã tải về: {output_path} ({size_mb:.1f} MB)")


def main():
    print("=" * 50)
    print("  FoxSMP PreGen - Daytona Deploy Script")
    print("=" * 50)

    # Khởi tạo Daytona client
    daytona = Daytona(api_key=DAYTONA_API_KEY)

    # Tạo sandbox mới
    print("\n🌐 Tạo Daytona sandbox...")
    sandbox = daytona.create(CreateSandboxParams(
        language="python",
        # Nếu có option chọn CPU/RAM, thêm vào đây
    ))
    print(f"  ✅ Sandbox ID: {sandbox.id}")

    try:
        # Bước 1: Kiểm tra server.jar
        print("\n🔍 Kiểm tra server.jar...")
        check_server_jar()

        # Bước 2: Upload tất cả files (bao gồm server.jar)
        upload_files(sandbox)

        # Bước 3: Khởi động và gen
        run_chunky(sandbox)

        print("\n" + "=" * 50)
        print("✅ Deploy xong! Server đang gen chunk.")
        print(f"   Sandbox ID: {sandbox.id}")
        print("\nKhi gen xong, chạy lệnh sau để tải world về:")
        print("   python deploy_daytona.py --download")
        print("=" * 50)

        # Lưu sandbox ID
        (PREGEN_DIR / ".sandbox_id").write_text(sandbox.id)

    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        raise


def download_mode():
    """Chế độ tải world về sau khi gen xong."""
    sandbox_id_file = PREGEN_DIR / ".sandbox_id"
    if not sandbox_id_file.exists():
        print("❌ Không tìm thấy .sandbox_id. Chạy deploy trước.")
        return

    sandbox_id = sandbox_id_file.read_text().strip()
    daytona = Daytona(api_key=DAYTONA_API_KEY)

    print(f"🔗 Kết nối sandbox: {sandbox_id}")
    sandbox = daytona.get(sandbox_id)

    download_world(sandbox)

    print("\n📋 Bước tiếp theo:")
    print("1. Giải nén: tar -xzf world.tar.gz -C E:\\Server\\")
    print("2. Restart Leaf server — sẽ tự convert MCA → LINEAR_V2")


if __name__ == "__main__":
    import sys

    if "--download" in sys.argv:
        download_mode()
    elif "--progress" in sys.argv:
        sandbox_id = (PREGEN_DIR / ".sandbox_id").read_text().strip()
        daytona = Daytona(api_key=DAYTONA_API_KEY)
        sandbox = daytona.get(sandbox_id)
        check_progress(sandbox)
    else:
        main()
