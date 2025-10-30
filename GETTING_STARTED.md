# Getting Started - ASUS GX10 Testing

## Hướng dẫn bắt đầu nhanh

### Bước 1: Cài đặt môi trường

#### Trên macOS/Linux:

```bash
# Di chuyển vào thư mục project
cd /Volumes/KINGSTON/test-gx10

# Tạo virtual environment
python3 -m venv venv

# Kích hoạt virtual environment
source venv/bin/activate

# Cài đặt dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

#### Trên Windows:

```bash
# Di chuyển vào thư mục project
cd test-gx10

# Tạo virtual environment
python -m venv venv

# Kích hoạt virtual environment
venv\Scripts\activate

# Cài đặt dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Bước 2: Kiểm tra hệ thống

```bash
# Kiểm tra GPU/NPU có được nhận diện không
python utils/system_info.py

# Lưu thông tin hệ thống
python utils/system_info.py --save --output results/system_info.json
```

**Kiểm tra quan trọng:**
- ✓ CUDA available: True (nếu dùng NVIDIA GPU)
- ✓ GPU được liệt kê với memory đầy đủ
- ✓ PyTorch version ≥ 2.0

### Bước 3: Download models (Tùy chọn)

Để tránh download models mỗi lần chạy test:

```bash
# Download tất cả models cần thiết (~10-15GB)
python utils/download_models.py
```

Models sẽ được cache tự động, bạn chỉ cần download một lần.

### Bước 4: Chuẩn bị test data

#### Cho Video Analytics tests:

Đặt video test vào thư mục `data/videos/`:

```bash
# Tạo thư mục nếu chưa có
mkdir -p data/videos

# Copy video test của bạn
cp /path/to/your/video.mp4 data/videos/sample.mp4
```

Hoặc download video mẫu từ internet:
- [Pexels Videos](https://www.pexels.com/videos/) (miễn phí)
- [Pixabay Videos](https://pixabay.com/videos/) (miễn phí)

#### Cho Real-Time tests:

Sử dụng webcam của bạn (không cần video file).

### Bước 5: Chạy tests

#### Chạy tất cả tests:

```bash
python run_all_tests.py --save
```

#### Chạy từng test riêng lẻ:

**Test 1: Real-Time Processing**
```bash
# Latency benchmark
python tests/01_realtime_processing/latency_benchmark.py --iterations 100 --save

# Webcam test (30 giây)
python tests/01_realtime_processing/webcam_inference.py --duration 30 --camera 0

# Video stream test
python tests/01_realtime_processing/video_stream_test.py --video data/videos/sample.mp4
```

**Test 2: Video Analytics**
```bash
# Object detection
python tests/02_video_analytics/object_detection.py --video data/videos/sample.mp4 --save-results

# Object tracking
python tests/02_video_analytics/video_tracking.py --video data/videos/sample.mp4 --save-results
```

**Test 3: FP4 Inference**
```bash
# Model quantization comparison
python tests/03_fp4_inference/model_quantization.py --iterations 100 --save

# Comprehensive inference benchmark
python tests/03_fp4_inference/inference_benchmark.py --iterations 100 --save
```

**Test 4: Image Generation**
```bash
# Stable Diffusion test (nhiều resolutions)
python tests/04_image_generation/stable_diffusion_test.py --num-images 3 --steps 50 --save

# Memory stress test
python tests/04_image_generation/memory_stress_test.py --save
```

### Bước 6: Xem kết quả

Kết quả được lưu trong thư mục `results/`:

```bash
# Xem cấu trúc kết quả
ls -la results/

# Xem system info
cat results/system_info.json

# Xem HTML report (trên macOS)
open results/test_report_*.html

# Trên Linux
xdg-open results/test_report_*.html

# Trên Windows
start results/test_report_*.html
```

## Troubleshooting

### Lỗi: CUDA not available

**Nguyên nhân:** GPU không được nhận diện

**Giải pháp:**
1. Kiểm tra driver NVIDIA:
   ```bash
   nvidia-smi
   ```
2. Cài đặt lại PyTorch với CUDA support:
   ```bash
   pip uninstall torch torchvision
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

### Lỗi: Out of Memory (OOM)

**Giải pháp:**
1. Giảm batch size trong config file
2. Giảm resolution cho image generation
3. Đóng các ứng dụng khác đang dùng GPU

### Lỗi: Model download fails

**Giải pháp:**
1. Kiểm tra kết nối internet
2. Thử download lại với VPN (nếu bị chặn)
3. Download manual từ Hugging Face và đặt vào thư mục `models/`

### Webcam không hoạt động

**Giải pháp:**
1. Kiểm tra camera ID:
   ```bash
   python tests/01_realtime_processing/webcam_inference.py --camera 0
   # Thử --camera 1, 2, ... nếu không được
   ```
2. Cấp quyền camera cho terminal/Python

## Tips & Best Practices

### 1. Chạy tests lần đầu
- Bắt đầu với iterations thấp (10-20) để test nhanh
- Tăng dần iterations khi đã ổn định

### 2. Tối ưu thời gian
- Download models trước với `utils/download_models.py`
- Chạy các test nhẹ trước (real-time, FP4)
- Chạy image generation sau cùng (lâu nhất)

### 3. So sánh hiệu năng
- Lưu kết quả mỗi lần test với `--save`
- So sánh JSON results giữa các lần chạy
- Theo dõi memory usage và temperature

### 4. Đánh giá kết quả
- Xem file `EVALUATION_GUIDE.md` để biết cách đọc metrics
- So sánh với thresholds trong `config/benchmark_config.yaml`
- Tham khảo bảng benchmark trong README.md

## Các lệnh hữu ích

```bash
# Chạy nhanh tất cả tests (ít iterations)
python run_all_tests.py --iterations 10 --num-images 1 --sd-steps 20

# Chỉ chạy real-time tests
python run_all_tests.py --tests realtime --save

# Chỉ chạy image generation
python run_all_tests.py --tests image --save

# Chạy trên CPU (để so sánh)
python run_all_tests.py --device cpu --iterations 10
```

## Liên hệ

Nếu gặp vấn đề không giải quyết được, hãy:
1. Kiểm tra log files trong `results/logs/`
2. Chạy `python utils/system_info.py` và lưu output
3. Báo cáo issue với thông tin system và log file

