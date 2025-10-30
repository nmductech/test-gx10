# Hướng Dẫn Chi Tiết: Nhận Diện Vật Thể và Xử Lý Video

## 📋 Mục Lục
1. [Giới Thiệu Các Loại Model](#1-giới-thiệu-các-loại-model)
2. [So Sánh Model: Yếu → Mạnh](#2-so-sánh-model-yếu--mạnh)
3. [Hướng Dẫn Test Chi Tiết](#3-hướng-dẫn-test-chi-tiết)
4. [Giải Thích Metrics](#4-giải-thích-metrics)
5. [Ví Dụ Thực Tế](#5-ví-dụ-thực-tế)

---

## 1. Giới Thiệu Các Loại Model

### 1.1 Họ YOLO (You Only Look Once)

YOLO là họ model phổ biến nhất cho nhận diện vật thể real-time. Hiện tại có nhiều phiên bản:

#### **YOLOv8 Series** (Khuyến nghị - Mới nhất 2023)
- **YOLOv8n** (Nano): Nhỏ nhất, nhanh nhất, yếu nhất
- **YOLOv8s** (Small): Nhỏ, nhanh, độ chính xác trung bình
- **YOLOv8m** (Medium): Cân bằng giữa tốc độ và độ chính xác
- **YOLOv8l** (Large): Lớn, chậm hơn, chính xác hơn
- **YOLOv8x** (Extra Large): Lớn nhất, chậm nhất, chính xác nhất

#### **YOLOv5 Series** (Vẫn phổ biến)
- YOLOv5n, YOLOv5s, YOLOv5m, YOLOv5l, YOLOv5x
- Tương tự YOLOv8 nhưng kiến trúc cũ hơn

#### **YOLOv7** 
- Hiệu năng cao, tốc độ tốt
- Phù hợp cho edge devices

#### **YOLO-NAS** (Neural Architecture Search)
- Model tối ưu bằng AI
- Hiệu năng tốt nhất trong class của nó

---

## 2. So Sánh Model: Yếu → Mạnh

### 2.1 Bảng So Sánh Tổng Quan

| Model | Kích Thước | Tốc Độ (FPS) | mAP@50-95 | RAM | Khuyến Nghị |
|-------|-----------|--------------|-----------|-----|-------------|
| **YOLOv8n** | 3.2 MB | 80-100+ | 37.3% | ~500 MB | Webcam, IoT, embedded |
| **YOLOv8s** | 11.2 MB | 60-80 | 44.9% | ~800 MB | Laptop, realtime apps |
| **YOLOv8m** | 25.9 MB | 40-60 | 50.2% | ~1.5 GB | Desktop, balanced |
| **YOLOv8l** | 43.7 MB | 30-40 | 52.9% | ~2.5 GB | Workstation, accuracy priority |
| **YOLOv8x** | 68.2 MB | 20-30 | 53.9% | ~4 GB | Server, highest accuracy |
| **YOLO-NAS-S** | 47 MB | 50-70 | 47.5% | ~2 GB | Production apps |
| **YOLO-NAS-M** | 67 MB | 40-50 | 51.9% | ~3 GB | High accuracy needs |
| **YOLO-NAS-L** | 79 MB | 30-40 | 52.2% | ~4 GB | Maximum accuracy |

*Ghi chú: FPS trên GPU NVIDIA RTX 3060 @ 640x640 input*

### 2.2 Chi Tiết Từng Model

#### 🟢 **YOLOv8n - Nano (Yếu nhất, Nhanh nhất)**

**Đặc điểm:**
- Kích thước: 3.2 MB (rất nhỏ)
- Parameters: 3.2M
- Tốc độ: 80-100+ FPS
- mAP@50-95: 37.3%

**Ưu điểm:**
- ✅ Cực kỳ nhanh
- ✅ Dùng ít RAM/VRAM
- ✅ Chạy tốt trên CPU
- ✅ Phù hợp embedded devices (Raspberry Pi, Jetson Nano)
- ✅ Realtime trên webcam

**Nhược điểm:**
- ❌ Độ chính xác thấp nhất
- ❌ Khó phát hiện vật thể nhỏ
- ❌ Dễ bị false positives

**Khi nào dùng:**
- Webcam realtime cần FPS cao
- Edge devices với RAM hạn chế
- Demo, prototype nhanh
- Không yêu cầu độ chính xác cao

**Ví dụ:**
```bash
# Download model
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt

# Test
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8n.pt \
    --device cuda
```

---

#### 🟡 **YOLOv8s - Small (Nhẹ, Cân bằng)**

**Đặc điểm:**
- Kích thước: 11.2 MB
- Parameters: 11.2M
- Tốc độ: 60-80 FPS
- mAP@50-95: 44.9%

**Ưu điểm:**
- ✅ Vẫn rất nhanh
- ✅ Độ chính xác khá hơn YOLOv8n đáng kể
- ✅ Phù hợp laptop, desktop thông thường
- ✅ Cân bằng tốt giữa tốc độ và độ chính xác

**Nhược điểm:**
- ❌ Vẫn kém chính xác so với model lớn hơn
- ❌ Khó xử lý scene phức tạp

**Khi nào dùng:**
- Ứng dụng production cần realtime
- Laptop/PC với GPU trung bình (GTX 1060+)
- Video surveillance cơ bản
- Mobile app development

**Ví dụ:**
```bash
python tests/02_video_analytics/video_tracking.py \
    --video data/videos/sample.mp4 \
    --model yolov8s.pt \
    --save-output
```

---

#### 🔵 **YOLOv8m - Medium (Chuẩn, Khuyến nghị)**

**Đặc điểm:**
- Kích thước: 25.9 MB
- Parameters: 25.9M
- Tốc độ: 40-60 FPS
- mAP@50-95: 50.2%

**Ưu điểm:**
- ✅ **ĐIỂM CÂN BẰNG TỐT NHẤT**
- ✅ Độ chính xác tốt cho hầu hết use cases
- ✅ Vẫn đủ nhanh cho realtime
- ✅ Phát hiện vật thể nhỏ tốt hơn
- ✅ Ít false positives

**Nhược điểm:**
- ❌ Cần GPU tốt (RTX 2060+) cho realtime 60 FPS
- ❌ Dùng nhiều RAM hơn (~1.5GB)

**Khi nào dùng:**
- **ĐÂY LÀ LỰA CHỌN MẶC ĐỊNH** cho hầu hết project
- Video analytics chuyên nghiệp
- Autonomous driving
- Retail analytics
- Security systems

**Ví dụ:**
```bash
# Test detection + tracking
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8m.pt \
    --conf 0.5 \
    --save-results \
    --save-output
```

---

#### 🟠 **YOLOv8l - Large (Mạnh, Chính xác cao)**

**Đặc điểm:**
- Kích thước: 43.7 MB
- Parameters: 43.7M
- Tốc độ: 30-40 FPS
- mAP@50-95: 52.9%

**Ưu điểm:**
- ✅ Độ chính xác cao
- ✅ Phát hiện vật thể nhỏ, xa rất tốt
- ✅ Ít bỏ sót (high recall)
- ✅ Phù hợp cho critical applications

**Nhược điểm:**
- ❌ Cần GPU mạnh (RTX 3060+)
- ❌ Chậm hơn, khó đạt 60 FPS
- ❌ Dùng nhiều VRAM (~2.5GB)

**Khi nào dùng:**
- Medical imaging
- Quality control trong manufacturing
- Forensics
- Khi độ chính xác quan trọng hơn tốc độ

**Ví dụ:**
```bash
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8l.pt \
    --conf 0.3 \
    --device cuda
```

---

#### 🔴 **YOLOv8x - Extra Large (Mạnh nhất, Chậm nhất)**

**Đặc điểm:**
- Kích thước: 68.2 MB
- Parameters: 68.2M
- Tốc độ: 20-30 FPS
- mAP@50-95: 53.9%

**Ưu điểm:**
- ✅ **ĐỘ CHÍNH XÁC CAO NHẤT** trong series YOLOv8
- ✅ Phát hiện vật thể cực nhỏ
- ✅ Robust với occlusion (vật bị che khuất)
- ✅ Tốt nhất cho critical missions

**Nhược điểm:**
- ❌ Rất chậm, khó realtime
- ❌ Cần GPU cao cấp (RTX 3080+)
- ❌ Dùng nhiều VRAM (~4GB)

**Khi nào dùng:**
- Research
- Offline video analysis (không cần realtime)
- Critical detection (medical, defense)
- Khi có GPU mạnh và không quan tâm tốc độ

**Ví dụ:**
```bash
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8x.pt \
    --conf 0.25 \
    --device cuda
```

---

### 2.3 Các Model Khác

#### **YOLO-NAS (Neural Architecture Search)**

YOLO-NAS là model được tối ưu tự động bằng AI:

| Model | mAP@50-95 | Params | Latency (ms) |
|-------|-----------|--------|--------------|
| YOLO-NAS-S | 47.5% | 12.9M | ~3.5 ms |
| YOLO-NAS-M | 51.9% | 33.9M | ~5.0 ms |
| YOLO-NAS-L | 52.2% | 44.1M | ~6.5 ms |

**Ưu điểm:**
- Kiến trúc được AI tự động tối ưu
- Hiệu năng inference tốt

**Nhược điểm:**
- Cần license từ Deci AI cho commercial use
- Ít documentation hơn YOLO

**Cách dùng:**
```python
from super_gradients.training import models

# Load YOLO-NAS
model = models.get("yolo_nas_m", pretrained_weights="coco")

# Inference
results = model.predict("image.jpg")
```

---

## 3. Hướng Dẫn Test Chi Tiết

### 3.1 Chuẩn Bị

#### Bước 1: Kích hoạt môi trường
```bash
cd /Volumes/KINGSTON/test-gx10
source venv/bin/activate
```

#### Bước 2: Tải models
```bash
# Download tất cả YOLOv8 models
python -c "
from ultralytics import YOLO
models = ['yolov8n.pt', 'yolov8s.pt', 'yolov8m.pt', 'yolov8l.pt', 'yolov8x.pt']
for m in models:
    print(f'Downloading {m}...')
    YOLO(m)
"
```

#### Bước 3: Chuẩn bị video test
```bash
# Tạo thư mục
mkdir -p data/videos

# Copy video của bạn
cp /path/to/video.mp4 data/videos/test_video.mp4

# Hoặc download video mẫu
# YouTube-DL, wget, hoặc từ Pexels/Pixabay
```

---

### 3.2 Test So Sánh Tất Cả Models

Tạo script test tất cả models cùng lúc:

```bash
# Tạo file compare_models.sh
cat > compare_models.sh << 'EOF'
#!/bin/bash

VIDEO="data/videos/sample.mp4"
MODELS=("yolov8n.pt" "yolov8s.pt" "yolov8m.pt" "yolov8l.pt" "yolov8x.pt")

echo "=========================================="
echo "  COMPARING ALL YOLO MODELS"
echo "=========================================="
echo ""

for MODEL in "${MODELS[@]}"; do
    echo "----------------------------------------"
    echo "Testing: $MODEL"
    echo "----------------------------------------"
    
    python tests/02_video_analytics/object_detection.py \
        --video "$VIDEO" \
        --model "$MODEL" \
        --device cuda \
        --save-results
    
    echo ""
    echo "Completed: $MODEL"
    echo ""
done

echo "=========================================="
echo "  ALL TESTS COMPLETED"
echo "=========================================="
EOF

chmod +x compare_models.sh
./compare_models.sh
```

---

### 3.3 Test Từng Model Chi Tiết

#### Test 1: Object Detection (Nhận diện vật thể)

```bash
# YOLOv8n - Nhanh nhất
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8n.pt \
    --conf 0.5 \
    --device cuda \
    --save-output \
    --save-results

# YOLOv8m - Cân bằng (khuyến nghị)
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8m.pt \
    --conf 0.5 \
    --device cuda \
    --save-output \
    --save-results

# YOLOv8x - Chính xác nhất
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8x.pt \
    --conf 0.4 \
    --device cuda \
    --save-output \
    --save-results
```

**Parameters giải thích:**
- `--video`: Đường dẫn đến video
- `--model`: Model YOLO (n/s/m/l/x)
- `--conf`: Confidence threshold (0.0-1.0)
  - Thấp hơn = nhiều detections, nhiều false positives
  - Cao hơn = ít detections, chính xác hơn
- `--device`: cuda (GPU) hoặc cpu
- `--save-output`: Lưu video có annotation
- `--save-results`: Lưu metrics JSON

---

#### Test 2: Object Tracking (Theo dõi vật thể)

```bash
# YOLOv8m tracking
python tests/02_video_analytics/video_tracking.py \
    --video data/videos/sample.mp4 \
    --model yolov8m.pt \
    --device cuda \
    --save-output \
    --save-results
```

**Tracking metrics:**
- **Total Tracks**: Số lượng vật thể unique được track
- **Active Tracks**: Số vật thể đang được track mỗi frame
- **Track Lifetime**: Vật thể được track trong bao nhiêu frames
- **ID Switches**: Số lần track bị mất và gán ID mới (càng ít càng tốt)

---

#### Test 3: Webcam Realtime

```bash
# Webcam với YOLOv8n (nhanh nhất)
python tests/01_realtime_processing/webcam_inference.py \
    --duration 30 \
    --camera 0 \
    --model yolov8n.pt

# Webcam với YOLOv8s (cân bằng)
python tests/01_realtime_processing/webcam_inference.py \
    --duration 30 \
    --camera 0 \
    --model yolov8s.pt
```

**Lưu ý:**
- Dùng YOLOv8n hoặc YOLOv8s cho webcam
- YOLOv8m/l/x sẽ chậm, FPS thấp

---

### 3.4 Test với CPU (So sánh)

```bash
# Test trên CPU để so sánh
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --model yolov8n.pt \
    --device cpu \
    --save-results
```

**Kết quả dự kiến:**
- CPU: 5-15 FPS với YOLOv8n
- GPU: 60-100 FPS với YOLOv8n
- Speedup: 6-10x với GPU

---

## 4. Giải Thích Metrics

### 4.1 FPS (Frames Per Second)

**Ý nghĩa:** Số frames xử lý được mỗi giây

**Đánh giá:**
- **≥60 FPS**: Xuất sắc - Smooth realtime
- **≥30 FPS**: Tốt - Realtime tốt
- **≥15 FPS**: Chấp nhận được - Realtime cơ bản
- **<15 FPS**: Yếu - Không đủ cho realtime

**Cách cải thiện:**
- Dùng model nhỏ hơn (n, s thay vì l, x)
- Giảm resolution input
- Dùng GPU mạnh hơn
- Optimize code (batch processing, TensorRT)

---

### 4.2 mAP (mean Average Precision)

**Ý nghĩa:** Độ chính xác trung bình của model

**Cách đọc:**
- **mAP@50**: Precision khi IoU ≥ 50%
- **mAP@50-95**: Precision trung bình từ IoU 50% đến 95%

**Đánh giá:**
- **>50%**: Rất tốt cho general use
- **40-50%**: Tốt
- **30-40%**: Trung bình
- **<30%**: Yếu

**Ví dụ:**
- YOLOv8n: 37.3% → Trung bình
- YOLOv8m: 50.2% → Rất tốt
- YOLOv8x: 53.9% → Xuất sắc

---

### 4.3 Confidence Score

**Ý nghĩa:** Model chắc chắn bao nhiêu % về detection

**Threshold thông dụng:**
- **0.25**: Liberal - Nhiều detections, nhiều false positives
- **0.50**: Standard - Cân bằng
- **0.70**: Conservative - Ít detections, chính xác cao

**Khi nào điều chỉnh:**
- Video tối, mờ → Giảm threshold (0.3-0.4)
- Cần độ chính xác cao → Tăng threshold (0.6-0.7)
- Realtime demo → Standard (0.5)

---

### 4.4 IoU (Intersection over Union)

**Ý nghĩa:** Độ overlap giữa predicted box và ground truth box

```
IoU = Area of Overlap / Area of Union
```

**Đánh giá:**
- **IoU > 0.7**: Detection rất tốt
- **IoU > 0.5**: Detection tốt (threshold phổ biến)
- **IoU > 0.3**: Detection chấp nhận được
- **IoU < 0.3**: Detection kém

---

### 4.5 Tracking Metrics

#### **Track Lifetime**
- Số frames một object được track liên tục
- Cao = Tracking ổn định

#### **ID Switches**
- Số lần track bị mất và gán ID mới
- Thấp = Tracking tốt
- **<0.01 switches/frame**: Xuất sắc
- **<0.05 switches/frame**: Tốt
- **>0.05 switches/frame**: Cần cải thiện

#### **Track Retention Rate**
```
Retention = (Avg Lifetime / Total Frames) × 100%
```
- **>50%**: Tracks persist lâu (tốt)
- **<30%**: Tracks ngắn (cần cải thiện)

---

## 5. Ví Dụ Thực Tế

### 5.1 Use Case: Security Camera

**Yêu cầu:**
- Realtime detection (≥25 FPS)
- Detect: person, car, bicycle
- 24/7 operation

**Model khuyến nghị:**
```bash
# YOLOv8s - Cân bằng tốt
python tests/02_video_analytics/video_tracking.py \
    --video rtsp://camera-ip/stream \
    --model yolov8s.pt \
    --conf 0.5 \
    --device cuda
```

**Lý do:**
- YOLOv8s: 60-80 FPS → Đủ cho realtime
- Độ chính xác 44.9% → Tốt cho security
- RAM thấp → Chạy 24/7 ổn định

---

### 5.2 Use Case: Retail Analytics

**Yêu cầu:**
- Count people in/out
- Track customer movement
- High accuracy

**Model khuyến nghị:**
```bash
# YOLOv8m - Độ chính xác cao hơn
python tests/02_video_analytics/video_tracking.py \
    --video data/videos/retail.mp4 \
    --model yolov8m.pt \
    --conf 0.6 \
    --device cuda
```

**Lý do:**
- YOLOv8m: 50.2% mAP → Accurate counting
- 40-60 FPS → Đủ nhanh
- Tracking ổn định → Ít ID switches

---

### 5.3 Use Case: Autonomous Vehicle

**Yêu cầu:**
- Detect: cars, pedestrians, traffic signs
- Real-time (≥30 FPS)
- High accuracy (safety critical)

**Model khuyến nghị:**
```bash
# YOLOv8l hoặc YOLOv8x
python tests/02_video_analytics/object_detection.py \
    --video data/videos/driving.mp4 \
    --model yolov8l.pt \
    --conf 0.4 \
    --device cuda
```

**Lý do:**
- Độ chính xác cao nhất có thể
- Detect vật nhỏ, xa
- Safety > Speed

---

### 5.4 Use Case: Webcam Demo

**Yêu cầu:**
- Laptop/PC thông thường
- Smooth 60 FPS
- Quick demo

**Model khuyến nghị:**
```bash
# YOLOv8n - Siêu nhanh
python tests/01_realtime_processing/webcam_inference.py \
    --duration 30 \
    --camera 0 \
    --model yolov8n.pt
```

**Lý do:**
- 80-100 FPS → Very smooth
- Chạy tốt cả trên CPU
- Instant startup

---

## 6. Tips & Tricks

### 6.1 Tăng FPS

```python
# 1. Giảm input resolution
model.predict(img, imgsz=320)  # Thay vì 640

# 2. Batch processing
results = model.predict(images, batch=8)

# 3. Half precision (FP16)
model.predict(img, half=True)

# 4. TensorRT optimization
model.export(format='engine')  # Export to TensorRT
```

### 6.2 Tăng Độ Chính Xác

```python
# 1. Dùng model lớn hơn
model = YOLO('yolov8x.pt')  # Thay vì yolov8n.pt

# 2. Test-time augmentation
results = model.predict(img, augment=True)

# 3. Ensemble nhiều models
results_n = model_n.predict(img)
results_m = model_m.predict(img)
# Combine results

# 4. Fine-tune trên dataset riêng
model.train(data='custom.yaml', epochs=100)
```

### 6.3 Giảm False Positives

```python
# 1. Tăng confidence threshold
results = model.predict(img, conf=0.7)  # Thay vì 0.5

# 2. Filter theo class
results = model.predict(img, classes=[0, 2])  # Chỉ person, car

# 3. NMS threshold
results = model.predict(img, iou=0.5)  # Non-max suppression
```

---

## 7. Benchmark Mẫu

### Kết quả test trên RTX 3060 (12GB):

| Model | FPS | mAP | VRAM | CPU | Latency |
|-------|-----|-----|------|-----|---------|
| YOLOv8n | 95.2 | 37.3% | 0.6 GB | 15% | 10.5 ms |
| YOLOv8s | 72.8 | 44.9% | 0.9 GB | 18% | 13.7 ms |
| YOLOv8m | 51.3 | 50.2% | 1.6 GB | 22% | 19.5 ms |
| YOLOv8l | 35.7 | 52.9% | 2.8 GB | 28% | 28.0 ms |
| YOLOv8x | 24.1 | 53.9% | 4.2 GB | 35% | 41.5 ms |

---

## 8. Troubleshooting

### Lỗi: CUDA Out of Memory

```bash
# Giải pháp 1: Dùng model nhỏ hơn
--model yolov8n.pt

# Giải pháp 2: Giảm batch size
model.predict(img, batch=1)

# Giải pháp 3: Clear cache
torch.cuda.empty_cache()
```

### FPS quá thấp

```bash
# Check GPU usage
nvidia-smi

# Dùng model nhỏ hơn
--model yolov8n.pt

# Giảm resolution
model.predict(img, imgsz=320)

# Enable half precision
model.predict(img, half=True)
```

### Độ chính xác thấp

```bash
# Dùng model lớn hơn
--model yolov8l.pt

# Giảm confidence threshold
--conf 0.3

# Test với augmentation
model.predict(img, augment=True)
```

---

## 9. Kết Luận

### Khuyến Nghị Chung:

1. **Bắt đầu với YOLOv8m** - Cân bằng tốt nhất
2. **YOLOv8n cho webcam** - Nhanh, smooth
3. **YOLOv8x cho production** - Accuracy cao nhất
4. **Test nhiều models** - So sánh kết quả
5. **Fine-tune cho dataset riêng** - Tăng accuracy

### Next Steps:

```bash
# 1. Test tất cả models
./compare_models.sh

# 2. Chọn model phù hợp
# 3. Fine-tune trên data riêng
# 4. Deploy và monitor
```

---

## 📚 Tài Liệu Tham Khảo

- [YOLOv8 Official Docs](https://docs.ultralytics.com/)
- [YOLO Papers](https://arxiv.org/abs/2305.09972)
- [Object Detection Metrics](https://github.com/rafaelpadilla/Object-Detection-Metrics)
- [Model Zoo](https://github.com/ultralytics/ultralytics)

---

**Tạo bởi:** Test Suite ASUS GX10  
**Ngày:** 2025-10-30  
**Phiên bản:** 1.0

