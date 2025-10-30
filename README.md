# ASUS GX10 Performance Testing Suite

## Giới thiệu
Project này được thiết kế để test toàn diện hiệu năng của máy ASUS GX10 với các workload AI/ML chuyên sâu.

## Các Test Cases

### 1. **Real-Time Processing**
- Real-time AI inference với webcam/video stream
- Đo latency, throughput, FPS
- Test khả năng xử lý real-time của NPU/GPU

### 2. **Video Analytics**
- Object detection và tracking trong video
- Face detection và recognition
- Action recognition
- Video segmentation

### 3. **FP4 AI Inference**
- Test tốc độ inference với FP4 quantization
- So sánh performance FP4 vs FP16 vs FP32
- Đo throughput và latency cải thiện

### 4. **High Resolution Image Generation**
- Stable Diffusion với resolution cao (1024x1024+)
- Test unified memory với large models
- Benchmark thời gian generation

## Cấu trúc Project

```
test-gx10/
├── README.md                          # File này
├── requirements.txt                   # Dependencies
├── setup.sh                          # Script cài đặt
├── config/                           # Configuration files
│   ├── test_config.yaml
│   └── benchmark_config.yaml
├── tests/                            # Test cases
│   ├── 01_realtime_processing/
│   │   ├── webcam_inference.py
│   │   ├── video_stream_test.py
│   │   └── latency_benchmark.py
│   ├── 02_video_analytics/
│   │   ├── object_detection.py
│   │   ├── video_tracking.py
│   │   ├── face_recognition.py
│   │   └── action_recognition.py
│   ├── 03_fp4_inference/
│   │   ├── model_quantization.py
│   │   ├── inference_benchmark.py
│   │   └── accuracy_comparison.py
│   └── 04_image_generation/
│       ├── stable_diffusion_test.py
│       ├── high_res_generation.py
│       └── memory_stress_test.py
├── utils/                            # Utilities
│   ├── benchmark.py
│   ├── metrics.py
│   ├── report_generator.py
│   └── system_info.py
├── models/                           # Thư mục chứa models (sẽ tự động tải)
├── data/                             # Thư mục chứa test data
│   ├── videos/
│   └── images/
├── results/                          # Kết quả test
│   └── reports/
└── run_all_tests.py                 # Script chạy tất cả tests
```

## 📖 Hướng dẫn sử dụng - ĐỌC ĐÂU TIÊN

### 🚀 Tài liệu chính (4 files):

1. **[VIDEO_TEST_GUIDE.md](VIDEO_TEST_GUIDE.md)** ⭐⭐⭐
   - Hướng dẫn test với video đã tải sẵn
   - Cách chạy script tự động
   - **BẮT ĐẦU TỪ ĐÂY!**

2. **[OBJECT_DETECTION_GUIDE.md](OBJECT_DETECTION_GUIDE.md)** ⭐⭐
   - Giải thích chi tiết các model (YOLOv8n → YOLOv8x)
   - So sánh từ yếu đến mạnh
   - Use cases thực tế

3. **[DETECTION_QUICK_REF.md](DETECTION_QUICK_REF.md)** ⭐
   - Tham khảo nhanh, cheat sheet
   - Lệnh hay dùng
   - Troubleshooting

4. **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)**
   - Xử lý lỗi chi tiết

---

## Yêu cầu hệ thống

- Python 3.10+
- CUDA 12.0+ (hoặc ROCm cho AMD)
- 16GB+ RAM
- 50GB+ dung lượng trống

## Cài đặt

### Bước 1: Clone và setup môi trường

```bash
cd /Volumes/KINGSTON/test-gx10

# Tạo virtual environment
python3 -m venv venv
source venv/bin/activate  # Trên Windows: venv\Scripts\activate

# Cài đặt dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Bước 2: Download models và test data

```bash
# Chạy script setup để tải models
python utils/download_models.py
```

### Bước 3: Kiểm tra system

```bash
# Kiểm tra thông tin GPU/NPU
python utils/system_info.py
```

## Chạy Tests

### Chạy tất cả tests

```bash
python run_all_tests.py --output results/full_report.html
```

### Chạy từng test riêng lẻ

#### 1. Real-Time Processing
```bash
python tests/01_realtime_processing/webcam_inference.py
python tests/01_realtime_processing/video_stream_test.py --video data/videos/sample.mp4
```

#### 2. Video Analytics
```bash
python tests/02_video_analytics/object_detection.py --video data/videos/sample.mp4
python tests/02_video_analytics/video_tracking.py --video data/videos/sample.mp4
```

#### 3. FP4 Inference Benchmark
```bash
python tests/03_fp4_inference/inference_benchmark.py --iterations 100
python tests/03_fp4_inference/accuracy_comparison.py
```

#### 4. High Resolution Image Generation
```bash
python tests/04_image_generation/stable_diffusion_test.py --resolution 1024
python tests/04_image_generation/memory_stress_test.py --resolution 2048
```

## Đánh giá kết quả

### Metrics quan trọng

#### Real-Time Processing
- **FPS (Frames Per Second)**: ≥30 FPS là tốt cho real-time
- **Latency**: <33ms cho 30 FPS, <16ms cho 60 FPS
- **CPU/GPU Usage**: Theo dõi resource utilization

#### Video Analytics
- **Inference Time**: Thời gian xử lý mỗi frame
- **Detection Accuracy**: mAP (mean Average Precision)
- **Tracking Stability**: ID switches, track retention

#### FP4 Inference
- **Throughput**: Images/second hoặc tokens/second
- **Speedup**: So với FP16/FP32 (mục tiêu: 2-4x nhanh hơn)
- **Accuracy Loss**: <5% là chấp nhận được

#### Image Generation
- **Generation Time**: Giây/image
- **Memory Usage**: GB memory sử dụng
- **Max Resolution**: Resolution tối đa có thể generate
- **Quality**: FID score, visual quality

### Benchmark Thresholds (GX10)

| Test Case | Metric | Good | Excellent |
|-----------|--------|------|-----------|
| Real-Time | FPS | ≥30 | ≥60 |
| Real-Time | Latency | <33ms | <16ms |
| Video Analytics | Detection FPS | ≥20 | ≥40 |
| FP4 Inference | Speedup vs FP16 | 2x | 4x+ |
| FP4 Inference | Accuracy Loss | <5% | <2% |
| Image Gen (1024x1024) | Time | <10s | <5s |
| Image Gen (2048x2048) | Time | <30s | <15s |
| Memory Usage | Available | >8GB | >16GB |

## Xem kết quả

Sau khi chạy tests, kết quả được lưu trong thư mục `results/`:

```bash
# Xem report HTML
open results/full_report.html

# Xem raw metrics
cat results/metrics_summary.json
```

## Troubleshooting

### GPU không được nhận diện
```bash
# Kiểm tra CUDA
nvidia-smi  # hoặc rocm-smi cho AMD

# Verify PyTorch
python -c "import torch; print(torch.cuda.is_available())"
```

### Out of Memory
- Giảm batch size trong config
- Giảm resolution cho image generation
- Enable gradient checkpointing

### Models tải chậm
- Models sẽ được cache sau lần đầu
- Kiểm tra kết nối internet
- Có thể download manual vào thư mục `models/`

## Liên hệ & Support

Nếu gặp vấn đề, vui lòng:
1. Kiểm tra log files trong `results/logs/`
2. Chạy `python utils/system_info.py` để thu thập thông tin hệ thống
3. Report issue với log file

## License

MIT License - Free to use for testing purposes

