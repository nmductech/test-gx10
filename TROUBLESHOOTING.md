# Troubleshooting Guide

## Mục lục
1. [GPU Issues](#gpu-issues)
2. [Memory Issues](#memory-issues)
3. [Installation Issues](#installation-issues)
4. [Model Download Issues](#model-download-issues)
5. [Test Execution Issues](#test-execution-issues)
6. [Performance Issues](#performance-issues)

---

## GPU Issues

### GPU không được nhận diện

**Triệu chứng:**
```
CUDA available: False
Device: cpu
⚠️ WARNING: CUDA not available! Tests may run on CPU only.
```

**Giải pháp:**

1. **Kiểm tra driver NVIDIA:**
```bash
nvidia-smi
```

Nếu lỗi, cài đặt driver:
- [NVIDIA Driver Downloads](https://www.nvidia.com/download/index.aspx)

2. **Kiểm tra CUDA toolkit:**
```bash
nvcc --version
```

3. **Cài lại PyTorch với CUDA:**
```bash
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

4. **Verify PyTorch CUDA:**
```bash
python -c "import torch; print(torch.cuda.is_available()); print(torch.version.cuda)"
```

### GPU có nhưng không được sử dụng

**Triệu chứng:**
- GPU utilization = 0% trong nvidia-smi
- Tests chạy chậm

**Giải pháp:**

1. **Explicitly chỉ định device:**
```bash
python run_all_tests.py --device cuda
```

2. **Kiểm tra GPU có bị process khác chiếm:**
```bash
nvidia-smi
# Xem cột "GPU-Util" và "Memory-Usage"
```

3. **Restart Python process và thử lại**

### Multiple GPUs - chọn GPU nào?

**Giải pháp:**
```bash
# Sử dụng GPU 0
export CUDA_VISIBLE_DEVICES=0
python run_all_tests.py

# Sử dụng GPU 1
export CUDA_VISIBLE_DEVICES=1
python run_all_tests.py

# Sử dụng GPU 0 và 1
export CUDA_VISIBLE_DEVICES=0,1
python run_all_tests.py
```

---

## Memory Issues

### Out of Memory (OOM)

**Triệu chứng:**
```
RuntimeError: CUDA out of memory. Tried to allocate X.XX GiB
```

**Giải pháp:**

1. **Giảm batch size:**
```bash
# Sửa trong config/test_config.yaml
fp4_inference:
  batch_sizes: [1, 2, 4]  # Thay vì [1, 4, 8, 16]
```

2. **Giảm resolution cho image generation:**
```bash
python tests/04_image_generation/stable_diffusion_test.py --resolution 512 512
```

3. **Enable memory optimizations:**
```python
# Trong test scripts, uncomment:
pipe.enable_model_cpu_offload()
pipe.enable_attention_slicing()
pipe.enable_vae_tiling()
```

4. **Clear cache giữa các tests:**
```bash
python -c "import torch; torch.cuda.empty_cache()"
```

5. **Giảm số images generate:**
```bash
python run_all_tests.py --num-images 1
```

### Memory leak

**Triệu chứng:**
- Memory tăng dần qua thời gian
- Tests sau chạy chậm hơn tests trước

**Giải pháp:**

1. **Chạy tests riêng lẻ:**
```bash
python tests/01_realtime_processing/latency_benchmark.py
# Restart
python tests/02_video_analytics/object_detection.py
```

2. **Manually clear cache:**
```python
import gc
import torch

torch.cuda.empty_cache()
gc.collect()
```

---

## Installation Issues

### pip install fails

**Triệu chứng:**
```
ERROR: Could not find a version that satisfies the requirement...
```

**Giải pháp:**

1. **Upgrade pip:**
```bash
pip install --upgrade pip setuptools wheel
```

2. **Install dependencies một cái một:**
```bash
pip install torch torchvision
pip install ultralytics
pip install diffusers transformers
```

3. **Check Python version:**
```bash
python --version  # Should be 3.10+
```

### conflicting dependencies

**Triệu chứng:**
```
ERROR: package has requirement X but you have Y
```

**Giải pháp:**

1. **Tạo clean virtual environment:**
```bash
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. **Use specific versions:**
```bash
pip install torch==2.1.0 torchvision==0.16.0
```

### Permission denied

**Triệu chứng:**
```
PermissionError: [Errno 13] Permission denied
```

**Giải pháp:**

1. **Không dùng sudo** với pip (dùng venv thay vì)

2. **Check permissions:**
```bash
chmod +x setup.sh
chmod -R u+w /Volumes/KINGSTON/test-gx10
```

---

## Model Download Issues

### Download chậm hoặc timeout

**Giải pháp:**

1. **Tăng timeout:**
```bash
export HF_HUB_DOWNLOAD_TIMEOUT=300
python utils/download_models.py
```

2. **Dùng mirror/proxy:**
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

3. **Download manual từ Hugging Face:**
- Truy cập [huggingface.co](https://huggingface.co)
- Download models và đặt vào thư mục `~/.cache/huggingface/`

### Models không tìm thấy

**Triệu chứng:**
```
OSError: Model not found
```

**Giải pháp:**

1. **Chạy download script:**
```bash
python utils/download_models.py
```

2. **Check cache directory:**
```bash
ls ~/.cache/huggingface/hub/
ls ~/.cache/torch/hub/
```

3. **Clear cache và download lại:**
```bash
rm -rf ~/.cache/huggingface/
python utils/download_models.py
```

---

## Test Execution Issues

### Webcam không hoạt động

**Triệu chứng:**
```
Error: Could not open camera 0
```

**Giải pháp:**

1. **Thử camera IDs khác:**
```bash
python tests/01_realtime_processing/webcam_inference.py --camera 1
python tests/01_realtime_processing/webcam_inference.py --camera 2
```

2. **Check permissions (macOS):**
- System Preferences → Security & Privacy → Camera
- Allow Terminal/Python

3. **Check camera đang được dùng:**
```bash
# macOS
lsof | grep "AppleCamera"

# Linux
ls /dev/video*
```

### Video file không load được

**Triệu chứng:**
```
Error: Could not open video
```

**Giải pháp:**

1. **Check file tồn tại:**
```bash
ls -la data/videos/sample.mp4
```

2. **Check codec support:**
```bash
ffmpeg -i data/videos/sample.mp4
```

3. **Convert video nếu cần:**
```bash
ffmpeg -i input.mp4 -c:v libx264 -c:a aac data/videos/sample.mp4
```

### Tests chạy quá lâu

**Giải pháp:**

1. **Giảm iterations:**
```bash
python run_all_tests.py --iterations 10
```

2. **Skip heavy tests:**
```bash
python run_all_tests.py --tests realtime fp4
```

3. **Giảm image generation steps:**
```bash
python run_all_tests.py --sd-steps 20
```

---

## Performance Issues

### FPS thấp hơn expected

**Nguyên nhân có thể:**

1. **GPU không được dùng**
   - Check: `nvidia-smi` trong khi chạy test
   - Fix: `--device cuda`

2. **CPU bottleneck**
   - Check: CPU usage cao (>90%)
   - Fix: Giảm num_threads, dùng GPU decode

3. **I/O bottleneck**
   - Check: Video trên HDD chậm
   - Fix: Copy video vào SSD

4. **Thermal throttling**
   - Check: GPU temperature
   - Fix: Cải thiện cooling

### Inconsistent results

**Nguyên nhân:**

1. **Background processes**
   - Close browser, IDE, etc.

2. **Power saving mode**
   - Disable power saving
   - Set performance mode

3. **GPU frequency throttling**
   ```bash
   nvidia-smi -q -d CLOCK
   ```

**Giải pháp:**

1. **Run tests nhiều lần:**
```bash
for i in {1..3}; do
    python tests/01_realtime_processing/latency_benchmark.py --save
done
```

2. **Check variance trong results:**
- High std_dev = không ổn định

---

## Debug Mode

### Enable verbose logging

```bash
# Trong test config
export PYTHONVERBOSE=1
python run_all_tests.py
```

### Save debug logs

```bash
python run_all_tests.py --save 2>&1 | tee debug.log
```

### Profile performance

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Run your test

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumtime')
stats.print_stats(20)
```

---

## Liên hệ Support

Nếu vấn đề vẫn chưa được giải quyết:

1. **Thu thập thông tin:**
```bash
python utils/system_info.py --save
# Copy results/system_info.json
```

2. **Include:**
   - System info JSON
   - Error message đầy đủ
   - Steps to reproduce
   - Output của `nvidia-smi`

3. **Create issue** với thông tin trên

---

**Common Commands Reference:**

```bash
# Check GPU
nvidia-smi
python -c "import torch; print(torch.cuda.is_available())"

# Clear cache
python -c "import torch; torch.cuda.empty_cache()"

# Reset environment
deactivate
rm -rf venv
./setup.sh

# Quick test
python tests/01_realtime_processing/latency_benchmark.py --iterations 10

# Full system check
python utils/system_info.py
```

