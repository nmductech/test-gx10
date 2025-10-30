# Quick Start - 5 phút để chạy test đầu tiên

## Cài đặt nhanh (macOS/Linux)

```bash
# Bước 1: Setup
cd /Volumes/KINGSTON/test-gx10
chmod +x setup.sh
./setup.sh

# Bước 2: Activate environment
source venv/bin/activate

# Bước 3: Kiểm tra GPU
python utils/system_info.py
```

## Cài đặt nhanh (Windows)

```bash
# Bước 1: Setup
cd test-gx10
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Bước 2: Kiểm tra GPU
python utils/system_info.py
```

## Test nhanh (không cần download models)

### Test 1: Latency Benchmark (2-3 phút)
```bash
# Test nhanh với 20 iterations
python tests/01_realtime_processing/latency_benchmark.py --iterations 20
```

**Kết quả mong đợi:**
```
Latency Benchmark
  Model: yolov8n
  Device: cuda

Benchmarking: 640x640 @ batch_size=1
  Average Latency: 18.5ms (FPS: 54.1)
  P95 Latency: 21.2ms
  
Rating: EXCELLENT ✓
```

### Test 2: Quantization Benchmark (3-4 phút)
```bash
# So sánh FP32, FP16, INT8
python tests/03_fp4_inference/model_quantization.py --iterations 50
```

**Kết quả mong đợi:**
```
FP32: 24.5ms
FP16: 12.3ms (speedup: 1.99x)
INT8: 8.1ms (speedup: 3.02x)

Estimated FP4: 4-6x speedup ✓
```

### Test 3: Webcam Real-time (30 giây)
```bash
# Test với webcam 30 giây
python tests/01_realtime_processing/webcam_inference.py --duration 30
```

**Kết quả mong đợi:**
- Thấy webcam feed với bounding boxes
- FPS hiển thị trên màn hình
- Press 'q' để thoát sớm

## Test đầy đủ (cần download models ~10GB)

### Bước 1: Download models (chỉ cần 1 lần)
```bash
python utils/download_models.py
```
Thời gian: ~15-30 phút tùy internet

### Bước 2: Chuẩn bị test video
```bash
# Download video mẫu hoặc dùng video của bạn
# Đặt vào: data/videos/sample.mp4
```

### Bước 3: Chạy tất cả tests
```bash
# Chạy quick test (10-15 phút)
python run_all_tests.py --iterations 20 --num-images 1 --sd-steps 20 --save

# Hoặc chạy full test (30-60 phút)
python run_all_tests.py --save
```

### Bước 4: Xem kết quả
```bash
# Xem HTML report
open results/test_report_*.html  # macOS
xdg-open results/test_report_*.html  # Linux
start results/test_report_*.html  # Windows

# Xem JSON
cat results/full_results.json
```

## Troubleshooting nhanh

### GPU không nhận diện
```bash
# Kiểm tra
nvidia-smi

# Nếu có lỗi, cài lại PyTorch
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Out of Memory
```bash
# Chạy với batch size nhỏ hơn
python tests/03_fp4_inference/inference_benchmark.py --batch-sizes 1 2
```

### Webcam không hoạt động
```bash
# Thử camera ID khác
python tests/01_realtime_processing/webcam_inference.py --camera 1
```

## Câu lệnh hữu ích

```bash
# Chỉ test real-time
python run_all_tests.py --tests realtime

# Chỉ test image generation
python run_all_tests.py --tests image --num-images 1 --sd-steps 20

# Test trên CPU (để so sánh)
python run_all_tests.py --device cpu --iterations 10

# Test nhanh nhất
python run_all_tests.py --iterations 10 --num-images 1 --sd-steps 10
```

## Đọc kết quả nhanh

### Real-time Test
- **FPS ≥ 60**: EXCELLENT ✓✓
- **FPS ≥ 30**: GOOD ✓
- **FPS < 30**: Cần cải thiện

### FP4 Inference
- **Speedup ≥ 4x**: EXCELLENT ✓✓
- **Speedup ≥ 2x**: GOOD ✓
- **Speedup < 2x**: Cần cải thiện

### Image Generation
- **1024×1024 < 5s**: EXCELLENT ✓✓
- **1024×1024 < 10s**: GOOD ✓
- **1024×1024 > 10s**: Cần cải thiện

## Tài liệu chi tiết

- **Hướng dẫn đầy đủ**: `GETTING_STARTED.md`
- **Đánh giá kết quả**: `EVALUATION_GUIDE.md`
- **Tất cả features**: `README.md`

**Chúc bạn test thành công! 🚀**

