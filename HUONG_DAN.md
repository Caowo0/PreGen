# 🗺️ PreGen Server - Hướng dẫn sử dụng

## Cấu trúc folder

```
PreGen/
├── server.jar          ← Copy bản Leaves build vào đây
├── start.sh            ← Script khởi động (Linux/Daytona)
├── eula.txt            ← Đã accept sẵn
├── server.properties   ← Tối ưu cho pre-gen
├── bukkit.yml          ← Tắt mob spawning, autosave
├── spigot.yml          ← Tắt entity processing
├── config/
│   ├── paper-global.yml       ← 8 worker threads, 4 I/O threads
│   └── paper-world-defaults.yml ← NO anti-xray, NO ticking
└── plugins/
    └── Chunky.jar      ← Đã copy sẵn
```

## Những gì đã tối ưu

| Tính năng | Trạng thái | Lý do |
|-----------|-----------|-------|
| Anti-Xray | ❌ TẮT | Tốn CPU nhất khi gen chunk |
| Mob spawning | ❌ TẮT | Không cần mob |
| Entity ticking | ❌ TẮT | Không có entity nào cần tick |
| Block entity ticking | ❌ TẮT | Không cần |
| Autosave | ❌ TẮT | Chunky tự save khi xong |
| Nether | ❌ TẮT | Gen overworld trước |
| Weather/Fire/Ice | ❌ TẮT | Giảm CPU |
| Watchdog | ⏸️ 10 phút | Tránh kill khi gen nặng |
| Region format | MCA | Nhanh hơn LINEAR khi gen |
| worker-threads | 8 | Tận dụng multi-core |
| io-threads | 4 | I/O song song |
| region-file-cache | 1024 | Cache nhiều region trong RAM |

## Cách sử dụng trên Daytona

### 1. Upload folder lên Daytona sandbox
```bash
# Upload toàn bộ folder PreGen lên sandbox
```

### 2. Copy bản Leaves server.jar vào folder
```bash
# Đảm bảo file tên là server.jar
mv leaves-26.1.2.jar server.jar
```

### 3. Set quyền và chạy
```bash
chmod +x start.sh
./start.sh
```

### 4. Chờ server khởi động xong, rồi dùng Chunky

```
# Vào console server, chạy lần lượt:

# Set world cần gen
chunky world world

# Set bán kính (blocks từ spawn) - VD: 5000 blocks = 10km x 10km
chunky radius 5000

# Set hình dạng gen
chunky shape square

# Bắt đầu gen!
chunky start
```

### 5. Theo dõi tiến độ
```
# Xem tiến độ
chunky progress

# Tạm dừng (có thể resume sau)
chunky pause

# Tiếp tục
chunky continue
```

### 6. Khi gen xong

```bash
# Dừng server
stop

# Nén folder world để download
tar -czf world.tar.gz world/
```

### 7. Copy về server chính
```
1. Download world.tar.gz từ Daytona
2. Giải nén vào e:\Server\world\
3. Leaf sẽ tự động convert MCA → LINEAR_V2 khi load
```

## ⚡ Tuỳ chỉnh theo CPU sandbox

Kiểm tra CPU cores trên Daytona:
```bash
nproc
```

Sửa `config/paper-global.yml`:
```yaml
chunk-system:
  # Công thức: min(nproc - 2, 10)
  # VD: 16 cores → worker-threads: 10
  worker-threads: 8
  io-threads: 4
```

## ⚠️ Lưu ý quan trọng

1. **Seed**: Nếu muốn gen cho world hiện tại, set `level-seed` trong
   `server.properties` giống server chính, HOẶC copy file `world/level.dat`
2. **RAM**: Sửa `-Xms4G -Xmx4G` trong `start.sh` theo RAM sandbox
3. **Nether/End**: Server này chỉ gen Overworld. Nếu cần gen Nether,
   set `enable-nether=true` trong `server.properties`
