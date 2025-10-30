# Quick Reference Card - ASUS GX10 Testing

## 🎯 CHEAT SHEET

### Máy Hiện Tại (Mac - KHÔNG có GPU)
```bash
cd /Volumes/KINGSTON/test-gx10
source venv/bin/activate
python demo_test.py                    # ✓ Chạy được
python utils/system_info.py            # ✓ Chạy được
cat EVALUATION_GUIDE.md                # ✓ Đọc documentation
# Tất cả các test khác ❌ KHÔNG chạy được
```

### Máy Thật (GX10 - CÓ GPU)
```bash
# ONE-TIME SETUP
cd test-gx10
./setup.sh
source venv/bin/activate
python utils/download_models.py        # ~15-30 phút

# CHẠY TESTS
# Quick (15-20 phút)
python run_all_tests.py --iterations 20 --num-images 1 --sd-steps 20 --save

# Full (60+ phút)
python run_all_tests.py --save

# XEM KẾT QUẢ
firefox results/test_report_*.html
```

---

## 📊 ĐÁNH GIÁ NHANH

### Real-Time Processing
| FPS | Rating | Ý nghĩa |
|-----|--------|---------|
| ≥60 | ✓✓ EXCELLENT | Xử lý 60fps video real-time |
| ≥30 | ✓ GOOD | Xử lý 30fps video real-time |
| <30 | ⚠ NEEDS WORK | Không đủ nhanh |

### FP4 Inference (QUAN TRỌNG!)
| Speedup | Rating | Target |
|---------|--------|--------|
| FP16 ≥2x | ✓✓ | Good |
| INT8 ≥4x | ✓✓ | Excellent |
| INT4 ≥5x | ✓✓ | Outstanding |

### Image Generation
| Resolution | Time | Rating |
|------------|------|--------|
| 1024×1024 | <5s | ✓✓ EXCELLENT |
| 1024×1024 | <10s | ✓ GOOD |
| 2048×2048 | <15s | ✓✓ EXCELLENT |
| 2048×2048 | <30s | ✓ GOOD |

---

## 🔍 TÌM KẾT QUẢ Ở ĐÂU

### File quan trọng nhất:
```bash
results/test_report_*.html        # ⭐ XEM FILE NÀY TRƯỚC
results/full_results.json         # Raw data
results/system_info.json          # System specs
```

### Metrics trong JSON:
```json
{
  "realtime": {
    "fps": {"avg": 55.3},           // ← FPS
    "latency": {"avg_ms": 18.1}     // ← Latency
  },
  "fp4_inference": {
    "fp16": {"speedup": 2.1},       // ← FP16 speedup
    "int8": {"speedup": 3.5}        // ← INT8 speedup
  },
  "image_generation": {
    "1024x1024": {"avg_time_s": 6.8} // ← Gen time
  }
}
```

---

## ❓ TROUBLESHOOTING

### GPU không nhận
```bash
nvidia-smi                                    # Check GPU
python -c "import torch; print(torch.cuda.is_available())"  # Check PyTorch
```
**Fix:** Cài lại NVIDIA driver & PyTorch

### Out of Memory
```bash
# Giảm batch size
python run_all_tests.py --iterations 10 --num-images 1 --sd-steps 20
```

### Tests chạy chậm
```bash
# Check GPU usage
watch -n 1 nvidia-smi
# GPU Util phải > 70%
```
**Nếu thấp:** CPU bottleneck, check drivers

---

## 📁 FILES QUAN TRỌNG

| File | Mục đích |
|------|----------|
| **HOW_TO_RUN.md** ⭐ | Hướng dẫn chi tiết |
| **EVALUATION_GUIDE.md** ⭐⭐ | Cách đánh giá kết quả |
| QUICK_START.md | Bắt đầu 5 phút |
| GETTING_STARTED.md | Setup đầy đủ |
| TROUBLESHOOTING.md | Xử lý lỗi |

---

## 🎓 CÁC LỆNH HỮU ÍCH

```bash
# System check
python utils/system_info.py

# Chỉ test 1 phần
python run_all_tests.py --tests realtime --save
python run_all_tests.py --tests fp4 --save
python run_all_tests.py --tests image --save

# Test riêng lẻ
python tests/01_realtime_processing/latency_benchmark.py --save
python tests/03_fp4_inference/model_quantization.py --save
python tests/04_image_generation/stable_diffusion_test.py --save

# Xem results
ls -la results/
cat results/full_results.json | jq '.'
```

---

## 🎯 CHECKLIST NHANH

### Setup (trên GX10)
- [ ] Copy project vào GX10
- [ ] Chạy `./setup.sh`
- [ ] Verify GPU: `nvidia-smi`
- [ ] Download models: `python utils/download_models.py`
- [ ] Test video ready: `ls data/videos/sample.mp4`

### Chạy Tests
- [ ] Activate venv: `source venv/bin/activate`
- [ ] Chạy: `python run_all_tests.py --save`
- [ ] Đợi 60+ phút
- [ ] Check results: `ls results/`

### Đánh Giá
- [ ] Mở `results/test_report_*.html`
- [ ] Check FPS ≥ 30
- [ ] Check FP16/INT8 speedup ≥ 2x/4x
- [ ] Check SD generation time
- [ ] So sánh với RTX 4080
- [ ] Overall rating: ?/12 checks

---

## 💡 KẾT LUẬN

### Máy Mac hiện tại:
- ✅ Dùng để **chuẩn bị** project
- ✅ **Đọc** documentation
- ✅ **Verify** code
- ❌ **KHÔNG** chạy được full tests

### Máy GX10 thật:
- ✅ **Setup** một lần
- ✅ **Download** models (~15-30 phút)
- ✅ **Chạy** tests (~60 phút)
- ✅ **Đánh giá** kết quả theo guide

### Documents đọc theo thứ tự:
1. **QUICK_START.md** - Hiểu tổng quan (5 phút)
2. **HOW_TO_RUN.md** ⭐ - Chi tiết cách chạy (10 phút)
3. **EVALUATION_GUIDE.md** ⭐⭐ - Cách đánh giá (15 phút)
4. **TROUBLESHOOTING.md** - Khi cần (on-demand)

---

**In file này ra và để bên cạnh khi test!** 📋

