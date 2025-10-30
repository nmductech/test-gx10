#!/usr/bin/env python3
"""
Demo Test - Chạy thử không cần GPU
Để test đầy đủ, cài PyTorch và models theo GETTING_STARTED.md
"""

import sys
import time
import json
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from utils.system_info import get_system_info, print_system_info
from utils.metrics import MetricsCollector
import os


def demo_system_check():
    """Demo: Kiểm tra hệ thống"""
    print("\n" + "="*80)
    print("DEMO 1: SYSTEM INFORMATION CHECK")
    print("="*80)
    
    info = print_system_info()
    
    # Save to results
    os.makedirs("results", exist_ok=True)
    with open("results/demo_system_info.json", 'w') as f:
        json.dump(info, f, indent=2)
    
    print("\n✓ System info saved to: results/demo_system_info.json")
    
    return info


def demo_video_info():
    """Demo: Kiểm tra video test"""
    print("\n" + "="*80)
    print("DEMO 2: VIDEO FILE CHECK")
    print("="*80)
    
    video_path = "data/videos/sample.mp4"
    
    if os.path.exists(video_path):
        size_mb = os.path.getsize(video_path) / (1024 * 1024)
        print(f"\n✓ Video file found: {video_path}")
        print(f"  Size: {size_mb:.2f} MB")
        
        # Try to get video info with opencv if available
        try:
            import cv2
            cap = cv2.VideoCapture(video_path)
            
            if cap.isOpened():
                fps = int(cap.get(cv2.CAP_PROP_FPS))
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                duration = total_frames / fps if fps > 0 else 0
                
                print(f"  Resolution: {width}x{height}")
                print(f"  FPS: {fps}")
                print(f"  Frames: {total_frames}")
                print(f"  Duration: {duration:.1f}s")
                
                cap.release()
                
                return {
                    "path": video_path,
                    "size_mb": size_mb,
                    "width": width,
                    "height": height,
                    "fps": fps,
                    "frames": total_frames,
                    "duration": duration
                }
            else:
                print("  ⚠ Could not open video (opencv issue)")
        except ImportError:
            print("  ℹ OpenCV not installed - install with: pip install opencv-python")
            print("  (Skipping detailed video info)")
        
        return {"path": video_path, "size_mb": size_mb}
    else:
        print(f"\n✗ Video not found: {video_path}")
        return None


def demo_benchmark():
    """Demo: Benchmark đơn giản"""
    print("\n" + "="*80)
    print("DEMO 3: SIMPLE BENCHMARK")
    print("="*80)
    
    print("\nSimulating CPU intensive task...")
    
    metrics = MetricsCollector("Demo Benchmark")
    metrics.start()
    
    # Simulate some work
    iterations = 50
    print(f"Running {iterations} iterations...")
    
    for i in range(iterations):
        start = time.time()
        
        # Simulate work (matrix multiplication)
        import random
        data = [random.random() for _ in range(10000)]
        result = sum(data) / len(data)
        
        elapsed = time.time() - start
        metrics.record_frame(elapsed)
        
        if (i + 1) % 10 == 0:
            print(f"  Progress: {i+1}/{iterations}")
    
    # Results
    summary = metrics.get_summary()
    
    print("\n" + "="*60)
    print("BENCHMARK RESULTS")
    print("="*60)
    
    if 'latency' in summary:
        print(f"\nLatency:")
        print(f"  Average: {summary['latency']['avg_ms']:.3f}ms")
        print(f"  Min: {summary['latency']['min_ms']:.3f}ms")
        print(f"  Max: {summary['latency']['max_ms']:.3f}ms")
        print(f"  Median: {summary['latency']['median_ms']:.3f}ms")
        print(f"  Std Dev: {summary['latency']['std_dev_ms']:.3f}ms")
    
    if 'fps' in summary:
        print(f"\nThroughput:")
        print(f"  Average: {summary['fps']['avg']:.1f} iterations/sec")
    
    print(f"\nDuration: {summary.get('duration_seconds', 0):.2f}s")
    print("="*60)
    
    # Save results
    metrics.save_metrics("results/demo_benchmark.json")
    
    return summary


def demo_performance_evaluation():
    """Demo: Đánh giá performance"""
    print("\n" + "="*80)
    print("DEMO 4: PERFORMANCE EVALUATION EXAMPLE")
    print("="*80)
    
    print("\nĐây là cách đánh giá kết quả tests thực tế:")
    print("\n" + "-"*60)
    print("REAL-TIME PROCESSING")
    print("-"*60)
    
    # Simulated results
    fps_examples = [
        (75.2, "EXCELLENT ✓✓", "Vượt yêu cầu 60 FPS"),
        (45.3, "GOOD ✓", "Đạt yêu cầu 30 FPS"),
        (25.1, "FAIR ⚠", "Gần đạt yêu cầu"),
        (15.8, "POOR ✗", "Chưa đạt yêu cầu real-time"),
    ]
    
    print("\nFPS Performance:")
    for fps, rating, note in fps_examples:
        print(f"  {fps:.1f} FPS → {rating} - {note}")
    
    print("\n" + "-"*60)
    print("FP4 INFERENCE")
    print("-"*60)
    
    print("\nSpeedup vs FP32:")
    speedup_examples = [
        ("FP16", 2.1, "GOOD ✓", "Đạt target 2x"),
        ("INT8", 3.5, "EXCELLENT ✓✓", "Gần target 4x"),
        ("INT4 (estimated)", 5.2, "EXCELLENT ✓✓", "Vượt target 4x"),
    ]
    
    for precision, speedup, rating, note in speedup_examples:
        print(f"  {precision}: {speedup:.1f}x → {rating} - {note}")
    
    print("\n" + "-"*60)
    print("IMAGE GENERATION")
    print("-"*60)
    
    print("\nStable Diffusion (1024x1024):")
    time_examples = [
        (4.2, "EXCELLENT ✓✓", "< 5s target"),
        (7.5, "GOOD ✓", "< 10s target"),
        (12.3, "FAIR ⚠", "> 10s, cần optimize"),
    ]
    
    for gen_time, rating, note in time_examples:
        print(f"  {gen_time:.1f}s → {rating} - {note}")
    
    print("\n" + "="*60)
    print("Đọc EVALUATION_GUIDE.md để biết chi tiết cách đánh giá!")
    print("="*60)


def main():
    """Run all demos"""
    print("="*80)
    print("ASUS GX10 TEST SUITE - DEMO RUN")
    print("="*80)
    print("\nNOTE: Đây là demo không cần GPU/models")
    print("Để chạy full tests, xem GETTING_STARTED.md")
    print("\n")
    
    # Demo 1: System check
    system_info = demo_system_check()
    
    # Demo 2: Video info
    video_info = demo_video_info()
    
    # Demo 3: Simple benchmark
    benchmark_results = demo_benchmark()
    
    # Demo 4: Performance evaluation guide
    demo_performance_evaluation()
    
    # Summary
    print("\n" + "="*80)
    print("DEMO COMPLETE!")
    print("="*80)
    
    print("\nFiles generated:")
    print("  ✓ results/demo_system_info.json")
    print("  ✓ results/demo_benchmark.json")
    
    print("\nNext steps to run FULL tests:")
    print("  1. Install dependencies: pip install -r requirements.txt")
    print("  2. Download models: python utils/download_models.py")
    print("  3. Run tests: python run_all_tests.py --save")
    print("\n  Hoặc đọc: QUICK_START.md, GETTING_STARTED.md")
    
    print("\n" + "="*80)
    print("Kết quả demo đã được lưu trong thư mục results/")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()

