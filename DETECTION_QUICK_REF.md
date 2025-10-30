# 🎯 NHẬN DIỆN VẬT THỂ - THAM KHẢO NHANH

## 📦 Cài Đặt Nhanh

```bash
cd /Volumes/KINGSTON/test-gx10
source venv/bin/activate
pip install ultralytics torch torchvision tabulate
```

---

## 🚀 Chạy Nhanh (3 Lệnh Chính)

### 1️⃣ Demo Nhanh Nhất
```bash
python quick_detection_demo.py --video data/videos/sample.mp4
```

### 2️⃣ So Sánh Models
```bash
python compare_detection_models.py \
    --video data/videos/sample.mp4 \
    --models yolov8n.pt yolov8s.pt yolov8m.pt \
    --save
```

### 3️⃣ Menu Tương Tác
```bash
./run_detection_tests.sh
```

---

## 🎮 Models YOLO - Chọn Model Nào?

| Tình Huống | Model | Lý Do |
|-----------|-------|-------|
| **Webcam realtime** | `yolov8n.pt` | Nhanh nhất (80-100 FPS) |
| **Demo/Test nhanh** | `yolov8s.pt` | Cân bằng tốt |
| **Production app** | `yolov8m.pt` | ⭐ **KHUYẾN NGHỊ** |
| **Độ chính xác cao** | `yolov8l.pt` | Accurate detection |
| **Critical missions** | `yolov8x.pt` | Chính xác nhất |

---

## 💡 Lệnh Hay Dùng

### Video Detection
```bash
# YOLOv8m (chuẩn)
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8m.pt \
    --save-results --save-output

# YOLOv8n (nhanh)
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8n.pt \
    --conf 0.5

# YOLOv8x (chính xác)
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8x.pt \
    --conf 0.4
```

### Video Tracking
```bash
python tests/02_video_analytics/video_tracking.py \
    --video data/videos/sample.mp4 \
    --model yolov8m.pt \
    --save-results
```

### Webcam
```bash
# 30 giây, YOLOv8n
python quick_detection_demo.py \
    --webcam \
    --model yolov8n.pt \
    --duration 30

# Camera khác
python quick_detection_demo.py \
    --webcam \
    --camera 1 \
    --model yolov8s.pt
```

### CPU Mode (không có GPU)
```bash
python quick_detection_demo.py \
    --video data/videos/sample.mp4 \
    --model yolov8n.pt \
    --device cpu
```

---

## 🎛️ Parameters Quan Trọng

### `--conf` (Confidence Threshold)
```bash
--conf 0.3   # Liberal: Nhiều detections, nhiều false positives
--conf 0.5   # Standard: Cân bằng (mặc định)
--conf 0.7   # Conservative: Ít detections, chính xác cao
```

**Khi nào điều chỉnh:**
- Video tối/mờ → Giảm (0.3-0.4)
- Cần độ chính xác → Tăng (0.6-0.7)
- Demo → Standard (0.5)

### `--device`
```bash
--device cuda   # GPU (nhanh)
--device cpu    # CPU (chậm)
```

### `--save-results` vs `--save-output`
```bash
--save-results   # Lưu JSON metrics
--save-output    # Lưu video có annotations
```

---

## 📊 Đọc Kết Quả

### FPS (Frames Per Second)
- **≥60 FPS**: 🏆 Xuất sắc
- **≥30 FPS**: ✅ Tốt (realtime)
- **≥15 FPS**: ⚠️ Chấp nhận
- **<15 FPS**: ❌ Yếu

### mAP (Độ chính xác)
- **>50%**: Rất tốt
- **40-50%**: Tốt
- **30-40%**: Trung bình
- **<30%**: Yếu

### Model Size vs Performance
```
yolov8n:  3 MB  →  95 FPS  →  37% mAP
yolov8s: 11 MB  →  73 FPS  →  45% mAP
yolov8m: 26 MB  →  51 FPS  →  50% mAP ⭐
yolov8l: 44 MB  →  36 FPS  →  53% mAP
yolov8x: 68 MB  →  24 FPS  →  54% mAP
```

---

## 🔧 Troubleshooting

### ❌ CUDA Out of Memory
```bash
# Dùng model nhỏ hơn
--model yolov8n.pt

# Hoặc dùng CPU
--device cpu
```

### ❌ FPS quá thấp
```bash
# Check GPU
nvidia-smi

# Dùng model nhỏ hơn
--model yolov8n.pt

# Giảm resolution (trong code)
model.predict(img, imgsz=320)  # thay vì 640
```

### ❌ Không tìm thấy video
```bash
# Kiểm tra đường dẫn
ls -la data/videos/

# Copy video test
cp /path/to/video.mp4 data/videos/sample.mp4
```

### ❌ Webcam không hoạt động
```bash
# Thử camera ID khác
--camera 0   # Mặc định
--camera 1   # Camera ngoài
--camera 2   # Camera thứ 3
```

---

## 📁 Cấu Trúc Kết Quả

```
results/
├── 02_video_analytics/
│   ├── detection_output.mp4        # Video có annotations
│   ├── tracking_output.mp4         # Video tracking
│   ├── object_detection_*.json     # Detection metrics
│   └── tracking_*.json             # Tracking metrics
├── model_comparison.json           # So sánh models
└── logs/                          # Log files
```

---

## 🎓 Use Cases Phổ Biến

### 1. Security Camera
```bash
# YOLOv8s - Realtime, ít RAM
python tests/02_video_analytics/video_tracking.py \
    --video rtsp://camera-ip/stream \
    --model yolov8s.pt \
    --conf 0.5
```

### 2. Retail Analytics (đếm người)
```bash
# YOLOv8m - Độ chính xác cao hơn
python tests/02_video_analytics/video_tracking.py \
    --video data/videos/retail.mp4 \
    --model yolov8m.pt \
    --conf 0.6
```

### 3. Autonomous Vehicle
```bash
# YOLOv8l/x - Chính xác nhất
python tests/02_video_analytics/object_detection.py \
    --video data/videos/driving.mp4 \
    --model yolov8l.pt \
    --conf 0.4
```

### 4. Webcam Demo (Laptop)
```bash
# YOLOv8n - Nhanh, smooth
python quick_detection_demo.py \
    --webcam \
    --model yolov8n.pt \
    --duration 60
```

---

## 📚 Tài Liệu Chi Tiết

### Đọc thêm:
```bash
# Hướng dẫn đầy đủ
cat OBJECT_DETECTION_GUIDE.md

# Hướng dẫn tổng quát
cat GETTING_STARTED.md

# Đánh giá kết quả
cat EVALUATION_GUIDE.md
```

---

## 🔥 One-Liners Hay

```bash
# Test nhanh 3 models
python compare_detection_models.py --video data/videos/sample.mp4 \
    --models yolov8n.pt yolov8s.pt yolov8m.pt --save

# Webcam 60s với YOLOv8n
python quick_detection_demo.py --webcam --duration 60 --model yolov8n.pt

# Detection + Tracking liên tiếp
python tests/02_video_analytics/object_detection.py --video data/videos/sample.mp4 \
    --model yolov8m.pt --save-results && \
python tests/02_video_analytics/video_tracking.py --video data/videos/sample.mp4 \
    --model yolov8m.pt --save-results

# So sánh tất cả models (full test)
python compare_detection_models.py --video data/videos/sample.mp4 \
    --models yolov8n.pt yolov8s.pt yolov8m.pt yolov8l.pt yolov8x.pt \
    --max-frames 500 --save
```

---

## 🎯 Khuyến Nghị Cuối Cùng

1. **Bắt đầu với:** `python quick_detection_demo.py --video data/videos/sample.mp4`
2. **Model mặc định:** `yolov8m.pt` (cân bằng tốt nhất)
3. **Webcam:** Dùng `yolov8n.pt` (nhanh nhất)
4. **Production:** Test nhiều models, chọn phù hợp
5. **Fine-tune:** Train lại trên dataset riêng để tăng accuracy

---

**Tạo bởi:** ASUS GX10 Testing Suite  
**Version:** 1.0  
**Ngày:** 2025-10-30

