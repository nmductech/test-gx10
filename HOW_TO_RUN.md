# Hướng dẫn Chạy Tests - Máy Thật vs Máy Hiện Tại

## 📱 TL;DR - Tóm tắt nhanh

### Máy hiện tại (Mac ARM64 - KHÔNG có NVIDIA GPU):
```bash
# Chỉ chạy được demo & CPU tests
cd /Volumes/KINGSTON/test-gx10
source venv/bin/activate
python demo_test.py
```

### Máy thật (ASUS GX10 - CÓ NVIDIA GPU):
```bash
# Chạy FULL tests với GPU
cd test-gx10
./setup.sh
source venv/bin/activate
python run_all_tests.py --save
```

---

## 🖥️ MÁY HIỆN TẠI (Mac ARM64)

### ❌ Hạn chế
- **KHÔNG có NVIDIA GPU** → Không chạy được CUDA tests
- **Không có NPU** → Không test được AI accelerator
- Chỉ test được **CPU-based tasks**

### ✅ Có thể làm gì

#### 1. Chạy Demo (đã làm)
```bash
cd /Volumes/KINGSTON/test-gx10
source venv/bin/activate
python demo_test.py
```

**Kết quả:**
- ✓ Kiểm tra system info
- ✓ Verify video file
- ✓ CPU benchmark đơn giản
- ✓ Xem examples về cách đánh giá

#### 2. Chuẩn bị và verify project
```bash
# Kiểm tra tất cả files
ls -la tests/
ls -la utils/
ls -la config/

# Đọc documentation
cat README.md
cat QUICK_START.md
cat EVALUATION_GUIDE.md

# Verify video test
ls -lh data/videos/sample.mp4
```

#### 3. Test utilities (không cần GPU)
```bash
# System info
python utils/system_info.py

# Check config files
cat config/test_config.yaml
cat config/benchmark_config.yaml
```

#### 4. Xem code của tests
```bash
# Xem test scripts để hiểu cách hoạt động
cat tests/01_realtime_processing/latency_benchmark.py
cat tests/03_fp4_inference/model_quantization.py
cat tests/04_image_generation/stable_diffusion_test.py
```

### 📝 Những gì KHÔNG chạy được trên Mac
```bash
# ❌ KHÔNG chạy được (cần NVIDIA GPU):
python tests/01_realtime_processing/webcam_inference.py  # Cần CUDA
python tests/02_video_analytics/object_detection.py      # Cần CUDA  
python tests/03_fp4_inference/model_quantization.py      # Cần CUDA
python tests/04_image_generation/stable_diffusion_test.py # Cần CUDA + 8GB VRAM
python run_all_tests.py                                   # Cần CUDA
```

### ✅ Vai trò của máy hiện tại
1. **Development & Verification**: Verify code hoạt động
2. **Documentation**: Đọc và hiểu tests
3. **Preparation**: Chuẩn bị project để copy sang GX10
4. **Demo**: Xem cách tests hoạt động

---

## 🚀 MÁY THẬT (ASUS GX10 với NVIDIA GPU)

### ✅ Yêu cầu
- ✓ **NVIDIA GPU** với CUDA support (RTX series hoặc tương đương)
- ✓ **16GB+ RAM** (32GB recommended)
- ✓ **50GB+ storage** trống (cho models)
- ✓ **Ubuntu/Windows** với NVIDIA drivers

### 📋 HƯỚNG DẪN TỪNG BƯỚC

---

### **Bước 1: Copy project sang GX10**

#### Option A: USB/External Drive
```bash
# Trên Mac (máy hiện tại)
# Project đã sẵn tại: /Volumes/KINGSTON/test-gx10

# Trên GX10
# Copy folder test-gx10 vào
cp -r /path/to/test-gx10 ~/
cd ~/test-gx10
```

#### Option B: Git (nếu có repo)
```bash
# Trên GX10
git clone <your-repo-url>
cd test-gx10
```

#### Option C: Network transfer
```bash
# SCP/rsync từ Mac sang GX10
scp -r /Volumes/KINGSTON/test-gx10 user@gx10:/home/user/
```

---

### **Bước 2: Kiểm tra GPU trên GX10**

```bash
# Kiểm tra NVIDIA GPU
nvidia-smi

# Phải thấy output tương tự:
# +-----------------------------------------------------------------------------+
# | NVIDIA-SMI 535.xx       Driver Version: 535.xx       CUDA Version: 12.2    |
# |-------------------------------+----------------------+----------------------+
# | GPU  Name        Persistence-M| Bus-Id        Disp.A | Volatile Uncorr. ECC |
# | ...
```

**Nếu không thấy GPU:**
```bash
# Cài NVIDIA driver
# Ubuntu:
sudo ubuntu-drivers autoinstall
sudo reboot

# Hoặc download từ: https://www.nvidia.com/drivers
```

---

### **Bước 3: Setup Environment trên GX10**

#### A. Automatic Setup (Recommended)
```bash
cd ~/test-gx10

# Chạy setup script
chmod +x setup.sh
./setup.sh

# Script sẽ:
# - Tạo virtual environment
# - Cài pip packages
# - Verify GPU
# - Tạo directories
```

#### B. Manual Setup
```bash
cd ~/test-gx10

# Tạo virtual environment
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Cài dependencies (MẤT 10-15 PHÚT)
pip install -r requirements.txt

# Verify PyTorch CUDA
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
# Phải thấy: CUDA available: True
```

---

### **Bước 4: Verify Setup**

```bash
source venv/bin/activate

# Kiểm tra system
python utils/system_info.py

# Phải thấy:
# ✓ CUDA Available: True
# ✓ GPU: [Tên GPU của bạn]
# ✓ CUDA Version: 12.x
# ✓ GPU Memory: X GB
```

**Expected output:**
```
PyTorch:
  Version: 2.1.0
  CUDA Available: True ✓
  CUDA Version: 12.1
  GPU Count: 1
  
GPU 0:
  Name: NVIDIA GeForce RTX 4080
  Total Memory: 16.00 GB
  Allocated: 0.00 GB
  Reserved: 0.00 GB
```

---

### **Bước 5: Download Models (10-15GB)**

```bash
# Download tất cả models cần thiết
python utils/download_models.py

# Sẽ download:
# - YOLOv8 models (~50MB)
# - ResNet, MobileNet (~200MB)
# - BERT (~500MB)
# - Stable Diffusion (~5GB)
# Total: ~10-15GB

# MẤT 15-30 PHÚT tùy internet
```

**Hoặc download từng model riêng:**
```bash
# Chỉ YOLO (nhanh)
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"

# Chỉ Stable Diffusion (lâu)
python -c "from diffusers import StableDiffusionPipeline; StableDiffusionPipeline.from_pretrained('stabilityai/stable-diffusion-2-1')"
```

---

### **Bước 6: Chuẩn bị Test Data**

```bash
# Video test đã có sẵn
ls data/videos/sample.mp4  # ✓

# Hoặc thêm video của bạn
cp /path/to/your/video.mp4 data/videos/sample.mp4

# Recommended: Video với people/cars/objects
# - Duration: 10-60 giây
# - Resolution: 720p hoặc 1080p
# - Format: MP4
```

---

### **Bước 7: CHẠY TESTS! 🚀**

#### Option 1: Quick Test (15-20 phút)
```bash
source venv/bin/activate

python run_all_tests.py \
    --iterations 20 \
    --num-images 1 \
    --sd-steps 20 \
    --save

# Chạy:
# ✓ Real-time: 20 iterations (thay vì 100)
# ✓ Video analytics: với sample video
# ✓ FP4: 20 iterations
# ✓ Image gen: 1 image, 20 steps (thay vì 50)
```

#### Option 2: Full Test (60+ phút)
```bash
source venv/bin/activate

python run_all_tests.py --save

# Chạy:
# ✓ Real-time: 100 iterations
# ✓ Video analytics: Full analysis
# ✓ FP4: 100 iterations, multiple precisions
# ✓ Image gen: 3 images/resolution, 50 steps
```

#### Option 3: Chạy từng test riêng

**Test 1: Real-Time Processing**
```bash
# Latency benchmark (nhanh, 3-5 phút)
python tests/01_realtime_processing/latency_benchmark.py \
    --iterations 100 \
    --save

# Webcam test (nếu có webcam)
python tests/01_realtime_processing/webcam_inference.py \
    --duration 30 \
    --save

# Video processing
python tests/01_realtime_processing/video_stream_test.py \
    --video data/videos/sample.mp4 \
    --save-metrics
```

**Test 2: Video Analytics**
```bash
# Object detection
python tests/02_video_analytics/object_detection.py \
    --video data/videos/sample.mp4 \
    --save-results

# Object tracking
python tests/02_video_analytics/video_tracking.py \
    --video data/videos/sample.mp4 \
    --save-results
```

**Test 3: FP4 Inference**
```bash
# Quantization comparison (quan trọng!)
python tests/03_fp4_inference/model_quantization.py \
    --iterations 100 \
    --save

# Comprehensive benchmark
python tests/03_fp4_inference/inference_benchmark.py \
    --iterations 100 \
    --save
```

**Test 4: Image Generation**
```bash
# Stable Diffusion (lâu nhất, 30-60 phút)
python tests/04_image_generation/stable_diffusion_test.py \
    --num-images 3 \
    --steps 50 \
    --save

# Memory stress test
python tests/04_image_generation/memory_stress_test.py \
    --save
```

---

### **Bước 8: Xem Kết Quả**

```bash
# List results
ls -la results/

# Xem HTML report (RECOMMENDED)
firefox results/test_report_*.html
# hoặc
google-chrome results/test_report_*.html

# Xem JSON raw data
cat results/full_results.json | jq '.'

# Xem system info
cat results/system_info.json | jq '.'

# Xem metrics của từng test
cat results/01_realtime/latency_benchmark_*.json | jq '.'
cat results/03_fp4_inference/quantization_*.json | jq '.'
```

---

### **Bước 9: Đánh giá Kết Quả**

Đọc file `EVALUATION_GUIDE.md` (xem phần dưới)

---

## 📊 CÁCH ĐÁNH GIÁ KẾT QUẢ

### 🎯 Performance Checklist

Sau khi chạy xong, check các metrics này:

#### ✅ Test 1: Real-Time Processing

**Tìm trong results:**
```json
{
  "fps": {
    "avg": 55.3,
    "min": 48.2,
    "max": 62.1
  },
  "latency": {
    "avg_ms": 18.1,
    "p95_ms": 21.2,
    "p99_ms": 23.5
  }
}
```

**Đánh giá:**
- ✓ **EXCELLENT** nếu:
  - FPS ≥ 60
  - Latency P95 < 20ms
  - Std dev < 5ms (stable)

- ✓ **GOOD** nếu:
  - FPS ≥ 30
  - Latency P95 < 35ms
  - Std dev < 10ms

- ⚠ **FAIR** nếu:
  - FPS ≥ 20
  - Latency P95 < 50ms

- ✗ **POOR** nếu:
  - FPS < 20

**Ý nghĩa:**
- **FPS**: Số frames xử lý được mỗi giây
  - 60 FPS = có thể xử lý video 60fps real-time
  - 30 FPS = có thể xử lý video 30fps real-time
  
- **P95 Latency**: 95% frames xử lý trong thời gian này
  - < 20ms = rất nhanh, consistent
  - > 50ms = chậm, có thể bị lag

#### ✅ Test 2: FP4 Inference (QUAN TRỌNG!)

**Tìm trong results:**
```json
{
  "fp32": {"avg_latency_ms": 24.5, "throughput": 40.8},
  "fp16": {"avg_latency_ms": 12.3, "throughput": 81.3},
  "int8": {"avg_latency_ms": 8.1, "throughput": 123.5}
}
```

**Tính Speedup:**
```
FP16 speedup = 24.5 / 12.3 = 1.99x
INT8 speedup = 24.5 / 8.1 = 3.02x
Estimated INT4 = 3.02 * 1.5 = ~4.5x
```

**Đánh giá:**
- ✓ **EXCELLENT** nếu:
  - FP16 speedup ≥ 2x
  - INT8 speedup ≥ 4x
  - Estimated INT4 ≥ 5x

- ✓ **GOOD** nếu:
  - FP16 speedup ≥ 1.5x
  - INT8 speedup ≥ 2.5x
  - Estimated INT4 ≥ 3.5x

**Ý nghĩa:**
- **Speedup** = Nhanh gấp bao nhiêu lần so với FP32
- **INT4/FP4** = Mục tiêu chính! Nhanh 4x = Excellent
- **Accuracy loss** phải < 5% mới chấp nhận được

#### ✅ Test 3: Image Generation

**Tìm trong results:**
```json
{
  "resolution": "1024x1024",
  "avg_time_s": 6.8,
  "peak_memory_mb": 4850.2
}
```

**Đánh giá:**

| Resolution | Time | Rating |
|------------|------|--------|
| 512×512 | < 2s | EXCELLENT |
| 1024×1024 | < 5s | EXCELLENT |
| 1024×1024 | < 10s | GOOD |
| 2048×2048 | < 15s | EXCELLENT |
| 2048×2048 | < 30s | GOOD |

**Ý nghĩa:**
- **Generation time** = Thời gian tạo 1 ảnh
- **Peak memory** = Memory cao nhất khi generate
- **Max resolution** = Resolution tối đa generate được (test unified memory)

#### ✅ Test 4: Video Analytics

**Tìm trong results:**
```json
{
  "processing_fps": 35.2,
  "video_fps": 30,
  "tracking": {
    "id_switches": 3,
    "retention_rate": 87.5
  }
}
```

**Đánh giá:**
- ✓ **Real-time capable** nếu: processing_fps ≥ video_fps
- ✓ **Stable tracking** nếu: id_switches < 5, retention > 80%

---

### 📈 So sánh với Competitors

**Tìm trong results và so sánh:**

| Metric | RTX 4090 | RTX 4080 | RTX 4070 | GX10 | Rating |
|--------|----------|----------|----------|------|--------|
| Real-time FPS | 120 | 90 | 60 | **?** | ? |
| FP16 speedup | 2.1x | 1.9x | 1.7x | **?** | ? |
| INT8 speedup | 3.8x | 3.2x | 2.8x | **?** | ? |
| 1024 SD time | 3.5s | 5.0s | 7.0s | **?** | ? |
| Max SD res | 2048 | 2048 | 1536 | **?** | ? |

**Kết luận:**
- Nếu GX10 ≥ RTX 4080 → **Excellent!**
- Nếu GX10 ≈ RTX 4070-4080 → **Good!**
- Nếu GX10 < RTX 4070 → Need optimization

---

### 🎓 Ví dụ thực tế

#### Kịch bản 1: Kết quả Excellent
```
Real-time FPS: 85.3 → EXCELLENT ✓✓
  (Giữa RTX 4080 và 4090)

FP16 speedup: 2.3x → EXCELLENT ✓✓
INT8 speedup: 4.1x → EXCELLENT ✓✓
  (Vượt target 4x!)

SD 1024×1024: 4.8s → EXCELLENT ✓✓
SD 2048×2048: 16.2s → EXCELLENT ✓✓
  (Cả hai đều trong threshold)

KẾT LUẬN: GX10 hiệu năng HIGH-END, 
          cạnh tranh trực tiếp RTX 4080/4090
```

#### Kịch bản 2: Kết quả Good
```
Real-time FPS: 52.1 → GOOD ✓
  (Vượt 30 FPS nhưng chưa đến 60)

FP16 speedup: 1.8x → GOOD ✓
INT8 speedup: 2.9x → GOOD ✓
  (Đạt minimum nhưng chưa đến 4x)

SD 1024×1024: 8.2s → GOOD ✓
SD 2048×2048: 25.3s → GOOD ✓

KẾT LUẬN: GX10 hiệu năng GOOD,
          tương đương RTX 4070
          Cần optimize để đạt 4x speedup
```

#### Kịch bản 3: Cần cải thiện
```
Real-time FPS: 22.5 → FAIR ⚠
FP16 speedup: 1.3x → FAIR ⚠
INT8 speedup: 1.9x → POOR ✗
SD 1024×1024: 15.2s → FAIR ⚠

VẤNĐỀ:
- GPU utilization thấp (< 50%)
  → CPU bottleneck hoặc driver issue
- INT8 speedup quá thấp
  → Quantization không tối ưu

KHUYẾN NGHỊ:
1. Check driver version
2. Enable CUDA optimizations
3. Optimize INT8 implementation
```

---

## 📝 CHECKLIST ĐÁNH GIÁ CUỐI CÙNG

In ra và check:

### Performance Metrics
- [ ] Real-time FPS ≥ 30 (GOOD) hoặc ≥ 60 (EXCELLENT)
- [ ] Latency P95 < 35ms (GOOD) hoặc < 20ms (EXCELLENT)
- [ ] FP16 speedup ≥ 1.5x (GOOD) hoặc ≥ 2x (EXCELLENT)
- [ ] INT8 speedup ≥ 2.5x (GOOD) hoặc ≥ 4x (EXCELLENT)
- [ ] SD 1024×1024 < 10s (GOOD) hoặc < 5s (EXCELLENT)
- [ ] SD 2048×2048 < 30s (GOOD) hoặc < 15s (EXCELLENT)

### System Health
- [ ] GPU utilization > 70% khi chạy tests
- [ ] Temperature < 85°C
- [ ] No thermal throttling
- [ ] Memory không bị OOM

### Quality Metrics
- [ ] Video tracking ID switches < 10
- [ ] Quantization accuracy loss < 5%
- [ ] Image generation quality tốt (visual check)

### Overall Rating
- **9-12 checks**: EXCELLENT ✓✓ - Production ready
- **6-8 checks**: GOOD ✓ - Suitable for most use cases
- **3-5 checks**: FAIR ⚠ - Needs optimization
- **< 3 checks**: POOR ✗ - Significant issues

---

## 🎯 TÓM TẮT

### Máy hiện tại (Mac):
```bash
# CHỈ làm được
✓ Chạy demo
✓ Verify code
✓ Đọc documentation
✓ Chuẩn bị project

# Copy sang GX10 để chạy thật
```

### Máy thật (GX10):
```bash
# Setup
./setup.sh
source venv/bin/activate
python utils/download_models.py

# Chạy tests
python run_all_tests.py --save

# Xem kết quả
firefox results/test_report_*.html

# Đánh giá theo EVALUATION_GUIDE.md
```

### Đánh giá kết quả:
1. Check FPS ≥ 30 (GOOD) or ≥ 60 (EXCELLENT)
2. Check FP16/INT8 speedup ≥ 2x/4x
3. Check SD generation time
4. So sánh với RTX 4080/4090
5. Overall rating: 9-12 checks = EXCELLENT

---

**Bạn có câu hỏi gì không? Tôi có thể giải thích thêm bất kỳ phần nào!** 😊

