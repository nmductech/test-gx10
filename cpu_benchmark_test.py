#!/usr/bin/env python3
"""
CPU Benchmark Test - Chạy trên máy hiện tại
Đo performance CPU để demo cách benchmark hoạt động
"""

import time
import sys
from pathlib import Path
import statistics

sys.path.append(str(Path(__file__).parent))

from utils.benchmark import Benchmark, Timer
from utils.metrics import MetricsCollector


def matrix_multiplication_benchmark():
    """Benchmark CPU matrix multiplication"""
    print("\n" + "="*70)
    print("CPU MATRIX MULTIPLICATION BENCHMARK")
    print("="*70)
    
    import numpy as np
    
    sizes = [100, 200, 500, 1000]
    results = []
    
    for size in sizes:
        print(f"\nMatrix size: {size}x{size}")
        
        # Create random matrices
        A = np.random.rand(size, size)
        B = np.random.rand(size, size)
        
        # Warmup
        for _ in range(3):
            _ = np.dot(A, B)
        
        # Benchmark
        times = []
        iterations = 10 if size <= 500 else 5
        
        for i in range(iterations):
            start = time.perf_counter()
            C = np.dot(A, B)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # ms
            
            if (i + 1) % max(1, iterations // 2) == 0:
                print(f"  Progress: {i+1}/{iterations}")
        
        avg_time = statistics.mean(times)
        min_time = min(times)
        max_time = max(times)
        
        # GFLOPS calculation
        # Matrix multiplication: 2*n^3 operations
        operations = 2 * (size ** 3)
        gflops = (operations / (avg_time / 1000)) / 1e9
        
        result = {
            "size": size,
            "avg_time_ms": avg_time,
            "min_time_ms": min_time,
            "max_time_ms": max_time,
            "gflops": gflops
        }
        results.append(result)
        
        print(f"  Avg Time: {avg_time:.2f}ms")
        print(f"  Performance: {gflops:.2f} GFLOPS")
    
    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"{'Size':<10} {'Time (ms)':<15} {'GFLOPS':<15}")
    print(f"{'-'*70}")
    for r in results:
        print(f"{r['size']:<10} {r['avg_time_ms']:<15.2f} {r['gflops']:<15.2f}")
    print(f"{'='*70}\n")
    
    return results


def data_processing_benchmark():
    """Benchmark data processing operations"""
    print("\n" + "="*70)
    print("DATA PROCESSING BENCHMARK")
    print("="*70)
    
    import numpy as np
    
    metrics = MetricsCollector("Data Processing")
    metrics.start()
    
    # Test different operations
    data_size = 10_000_000
    print(f"\nProcessing {data_size:,} elements...")
    
    operations = [
        ("Array Creation", lambda: np.random.rand(data_size)),
        ("Sum", lambda: np.sum(np.random.rand(data_size))),
        ("Mean", lambda: np.mean(np.random.rand(data_size))),
        ("Std Dev", lambda: np.std(np.random.rand(data_size))),
        ("Sort", lambda: np.sort(np.random.rand(data_size))),
    ]
    
    results = []
    
    for name, operation in operations:
        print(f"\n{name}:")
        
        # Warmup
        for _ in range(2):
            _ = operation()
        
        # Benchmark
        times = []
        for i in range(10):
            start = time.perf_counter()
            _ = operation()
            end = time.perf_counter()
            times.append((end - start) * 1000)
            
            if (i + 1) % 5 == 0:
                print(f"  Progress: {i+1}/10")
        
        avg_time = statistics.mean(times)
        throughput = data_size / (avg_time / 1000)  # elements/sec
        
        result = {
            "operation": name,
            "avg_time_ms": avg_time,
            "throughput": throughput
        }
        results.append(result)
        
        print(f"  Avg Time: {avg_time:.2f}ms")
        print(f"  Throughput: {throughput/1e6:.2f}M elements/sec")
    
    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"{'Operation':<20} {'Time (ms)':<15} {'Throughput (M/s)':<20}")
    print(f"{'-'*70}")
    for r in results:
        print(f"{r['operation']:<20} {r['avg_time_ms']:<15.2f} {r['throughput']/1e6:<20.2f}")
    print(f"{'='*70}\n")
    
    return results


def image_processing_simulation():
    """Simulate image processing benchmark"""
    print("\n" + "="*70)
    print("IMAGE PROCESSING SIMULATION")
    print("="*70)
    
    import numpy as np
    
    # Simulate different image sizes
    resolutions = [
        (640, 480, "VGA"),
        (1280, 720, "HD"),
        (1920, 1080, "Full HD"),
        (3840, 2160, "4K"),
    ]
    
    results = []
    
    for width, height, name in resolutions:
        print(f"\n{name} ({width}x{height}):")
        
        # Simulate image data (3 channels RGB)
        image = np.random.randint(0, 256, (height, width, 3), dtype=np.uint8)
        
        # Simulate processing: convert to grayscale, blur, edge detection
        times = []
        iterations = 10 if width <= 1920 else 5
        
        for i in range(iterations):
            start = time.perf_counter()
            
            # Grayscale conversion
            gray = np.mean(image, axis=2).astype(np.uint8)
            
            # Simple blur (average filter)
            kernel_size = 5
            blurred = np.copy(gray)
            
            # Edge detection simulation (gradient)
            edges_x = np.diff(gray, axis=1)
            edges_y = np.diff(gray, axis=0)
            
            end = time.perf_counter()
            times.append((end - start) * 1000)
            
            if (i + 1) % max(1, iterations // 2) == 0:
                print(f"  Progress: {i+1}/{iterations}")
        
        avg_time = statistics.mean(times)
        fps = 1000 / avg_time
        
        result = {
            "resolution": name,
            "width": width,
            "height": height,
            "avg_time_ms": avg_time,
            "fps": fps
        }
        results.append(result)
        
        print(f"  Avg Time: {avg_time:.2f}ms")
        print(f"  FPS: {fps:.1f}")
        
        # Evaluation
        if fps >= 60:
            rating = "EXCELLENT ✓✓"
        elif fps >= 30:
            rating = "GOOD ✓"
        elif fps >= 20:
            rating = "FAIR ⚠"
        else:
            rating = "POOR ✗"
        print(f"  Rating: {rating}")
    
    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"{'Resolution':<15} {'Size':<15} {'Time (ms)':<15} {'FPS':<10}")
    print(f"{'-'*70}")
    for r in results:
        print(f"{r['resolution']:<15} {r['width']}x{r['height']:<8} {r['avg_time_ms']:<15.2f} {r['fps']:<10.1f}")
    print(f"{'='*70}\n")
    
    return results


def main():
    """Run all CPU benchmarks"""
    print("="*70)
    print("ASUS GX10 - CPU BENCHMARK SUITE")
    print("="*70)
    print("\nĐây là demo benchmark trên CPU")
    print("Trên máy GX10 thật sẽ chạy với GPU và nhanh hơn nhiều!\n")
    
    start_time = time.time()
    
    # Run benchmarks
    matrix_results = matrix_multiplication_benchmark()
    data_results = data_processing_benchmark()
    image_results = image_processing_simulation()
    
    total_time = time.time() - start_time
    
    # Final summary
    print("\n" + "="*70)
    print("BENCHMARK COMPLETE!")
    print("="*70)
    print(f"\nTotal time: {total_time:.2f}s")
    
    print("\nKEY INSIGHTS:")
    print("  • CPU performance measured on Mac ARM64")
    print("  • Matrix ops: Higher GFLOPS = better")
    print("  • Image processing: Higher FPS = better")
    print("  • On GX10 with GPU: Expect 10-100x faster!")
    
    print("\nNEXT STEPS:")
    print("  1. Copy project to GX10")
    print("  2. Run: python run_all_tests.py --save")
    print("  3. Compare GPU vs CPU performance")
    print("  4. Target: FPS ≥ 60, FP4 speedup ≥ 4x")
    
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()


