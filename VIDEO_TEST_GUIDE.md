# 🎬 Hướng Dẫn Test Video Đã Tải

## ✅ Video Đã Có Sẵn

Tôi đã tải cho bạn **3 video test chất lượng**:

```
data/videos/
├── pedestrians.mp4 (5.2MB)    - Người đi bộ
├── cars.mp4 (2.7MB)           - Xe hơi giao thông
├── face_walking.mp4 (6.1MB)   - Khuôn mặt + người đi
└── sample.mp4                 - Link đến pedestrians.mp4
```

### 📋 Thông Tin Các Video:

#### 1. pedestrians.mp4(Người đi bộ) ⭐
- **Độ khó**: Trung bình
- **Nội dung**: Nhiều người đi bộ trong thành phố
- **Tốt cho**: Object detection, tracking cơ bản
- **Features**: Multiple people, occlusion, varying scales

#### 2. cars.mp4 (Xe hơi)
- **Độ khó**: Trung bình-Khó
- **Nội dung**: Giao thông đường phố
- **Tốt cho**: Vehicle detection, speed testing
- **Features**: Fast movement, different vehicle types

#### 3. face_walking.mp4 (Khuôn mặt)
- **Độ khó**: Trung bình
- **Nội dung**: Người đi kèm khuôn mặt rõ
- **Tốt cho**: Face + body detection
- **Features**: Multiple people, close-up faces

---

## 🚀 Cách Chạy Test (CỰC KỲ DỄ!)

### Phương Pháp 1: Script Tự Động (KHUYẾN NGHỊ) ⭐

```bash
./run_detection_tests.sh
```

**Script sẽ hỏi bạn 3 bước:**

#### BƯỚC 1: Chọn chế độ
```
1) 📹 Test với VIDEO
2) 🎥 Test REALTIME (webcam)
```

#### BƯỚC 2: Chọn video (nếu chọn VIDEO)
```
📹 VIDEO TEST HIỆN CÓ

  1) cars.mp4 (2.7M)
  2) face_walking.mp4 (6.1M)
  3) pedestrians.mp4 (5.2M)

  0) Nhập đường dẫn khác
  d) Tải thêm video mẫu

Chọn video [0-9/d]:
```

#### BƯỚC 3: Chọn loại test
```
  1) ⚡ Quick Demo - Chạy nhanh với YOLOv8m
  2) 📊 So sánh tất cả models (n/s/m/l/x)
  3) 🎯 Test model cụ thể
  4) 🔍 Test tracking
  5) 🚀 Chạy tất cả tests chi tiết
```

### Phương Pháp 2: Command Line Trực Tiếp

#### Test với pedestrians.mp4:
```bash
# Quick demo
python quick_detection_demo.py --video data/videos/pedestrians.mp4

# So sánh models
python compare_detection_models.py \
    --video data/videos/pedestrians.mp4 \
    --models yolov8n.pt yolov8s.pt yolov8m.pt \
    --save
```

#### Test với cars.mp4:
```bash
# Detection
python tests/02_video_analytics/object_detection.py \
    --video data/videos/cars.mp4 \
    --model yolov8m.pt \
    --save-results

# Tracking
python tests/02_video_analytics/video_tracking.py \
    --video data/videos/cars.mp4 \
    --model yolov8m.pt \
    --save-results
```

#### Test với face_walking.mp4:
```bash
python quick_detection_demo.py --video data/videos/face_walking.mp4
```

---

## 🎯 Ví Dụ Thực Tế

### Test 1: Quick Demo Nhanh
```bash
# Chạy script
./run_detection_tests.sh

# Chọn:
[Bước 1] 1 (Video)
[Bước 2] 3 (pedestrians.mp4)
[Bước 3] 1 (Quick demo)

# Kết quả: Hiển thị video với detection realtime!
```

### Test 2: So Sánh Models
```bash
# Chạy script
./run_detection_tests.sh

# Chọn:
[Bước 1] 1 (Video)
[Bước 2] 2 (cars.mp4) 
[Bước 3] 2 (So sánh tất cả)

# Kết quả: Bảng so sánh hiệu năng 5 models!
```

### Test 3: Test Webcam
```bash
# Chạy script
./run_detection_tests.sh

# Chọn:
[Bước 1] 2 (Realtime)
[Bước 2] Camera ID: 0, Duration: 30s
[Bước 3] 1 (Quick demo)

# Kết quả: Webcam với YOLO realtime!
```

---

## 📊 Kết Quả Mong Đợi

### Với YOLOv8m (khuyến nghị):
- **FPS**: 40-60 (tùy GPU)
- **Detections**: 2-10 objects/frame
- **Accuracy**: Tốt cho hầu hết use cases

### So Sánh Models:

| Model | FPS Dự Kiến | Use Case |
|-------|-------------|----------|
| YOLOv8n | 80-100 | Webcam, demo nhanh |
| YOLOv8s | 60-80 | Laptop, realtime apps |
| YOLOv8m | 40-60 | **CÂN BẰNG TỐT** |
| YOLOv8l | 30-40 | Accuracy cao |
| YOLOv8x | 20-30 | Maximum accuracy |

---

## 💡 Tips & Tricks

### 1. Chọn Video Nào?

**Pedestrians.mp4** (⭐ Khuyến nghị bắt đầu):
- Video cân bằng nhất
- Nhiều objects để detect
- Tốt cho học

**Cars.mp4** (Thử thách tốc độ):
- Test với moving objects
- Tốt cho benchmark FPS

**Face_walking.mp4** (Face detection):
- Kết hợp face + body
- Tốt cho multi-object

### 2. Model Nào Cho Video Nào?

```
Pedestrians.mp4 → YOLOv8m (cân bằng)
Cars.mp4        → YOLOv8s (nhanh, đủ chính xác)
Face_walking    → YOLOv8m (accuracy tốt hơn)
```

### 3. Tải Thêm Video

```bash
# Tự động tải video mẫu
./download_videos.sh --all

# Hoặc trong menu script, chọn 'd'
```

---

## 🔧 Troubleshooting

### Video không chạy?
```bash
# Kiểm tra video tồn tại
ls -lh data/videos/

# Chạy lại download
./download_videos.sh --all
```

### FPS quá thấp?
```bash
# Dùng model nhỏ hơn
--model yolov8n.pt

# Hoặc giảm độ phân giải (trong code)
```

### CUDA Out of Memory?
```bash
# Dùng CPU mode
--device cpu

# Hoặc model nhỏ hơn
--model yolov8n.pt
```

---

## 📁 Cấu Trúc Kết Quả

```
results/
├── 02_video_analytics/
│   ├── detection_output.mp4       # Video đã annotate
│   ├── tracking_output.mp4
│   ├── object_detection_*.json    # Metrics
│   └── tracking_*.json
├── model_comparison.json          # So sánh models
└── logs/
```

---

## 🎓 Lộ Trình Học

### Ngày 1: Làm Quen
```bash
# Test pedestrians.mp4 với quick demo
./run_detection_tests.sh
→ Chọn: 1, 3, 1
```

### Ngày 2: So Sánh
```bash
# So sánh 3 models với cars.mp4
./run_detection_tests.sh
→ Chọn: 1, 2, 2
```

### Ngày 3: Tracking
```bash
# Test tracking với pedestrians.mp4
./run_detection_tests.sh
→ Chọn: 1, 3, 4
```

### Ngày 4: Webcam
```bash
# Test webcam realtime
./run_detection_tests.sh
→ Chọn: 2, (0, 30), 1
```

---

## 🌟 Quick Commands (Copy-Paste)

### Test Nhanh Nhất:
```bash
./run_detection_tests.sh
# Chọn: 1 → 3 → 1
```

### So Sánh Models:
```bash
python compare_detection_models.py \
    --video data/videos/pedestrians.mp4 \
    --models yolov8n.pt yolov8s.pt yolov8m.pt \
    --save
```

### Tracking:
```bash
python tests/02_video_analytics/video_tracking.py \
    --video data/videos/pedestrians.mp4 \
    --model yolov8m.pt \
    --save-results
```

### Webcam:
```bash
python quick_detection_demo.py \
    --webcam \
    --model yolov8n.pt \
    --duration 30
```

---

## 📚 Tài Liệu Liên Quan

- **OBJECT_DETECTION_GUIDE.md** - Hướng dẫn đầy đủ models
- **DETECTION_QUICK_REF.md** - Tham khảo nhanh
- **VIDEO_DETECTION_SUMMARY.md** - Tổng quan

---

## ✨ Bắt Đầu Ngay!

```bash
# 1. Chạy script
./run_detection_tests.sh

# 2. Làm theo hướng dẫn trên màn hình

# 3. Enjoy! 🎉
```

**Chúc bạn test thành công!** 🚀

---

**Tạo bởi:** ASUS GX10 Testing Suite  
**Version:** 2.0  
**Ngày:** 2025-10-30

