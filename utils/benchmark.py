#!/usr/bin/env python3
"""
Benchmark Utilities for ASUS GX10 Testing
Provides timing, memory tracking, and performance measurement tools
"""

import time
import functools
import json
from typing import Dict, List, Any, Callable
from dataclasses import dataclass, asdict
from datetime import datetime
import statistics


@dataclass
class BenchmarkResult:
    """Store benchmark results"""
    name: str
    iterations: int
    total_time: float
    avg_time: float
    min_time: float
    max_time: float
    median_time: float
    std_dev: float
    throughput: float  # items/second
    memory_peak_mb: float
    timestamp: str
    metadata: Dict[str, Any] = None
    
    def to_dict(self):
        return asdict(self)


class Timer:
    """Context manager for timing code blocks"""
    
    def __init__(self, name: str = "Timer"):
        self.name = name
        self.start_time = None
        self.end_time = None
        self.elapsed = None
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self
    
    def __exit__(self, *args):
        self.end_time = time.perf_counter()
        self.elapsed = self.end_time - self.start_time
        print(f"{self.name}: {self.elapsed:.4f} seconds")
    
    def get_elapsed(self) -> float:
        """Get elapsed time in seconds"""
        return self.elapsed


class MemoryTracker:
    """Track memory usage during execution"""
    
    def __init__(self):
        self.peak_memory_mb = 0
        self.start_memory_mb = 0
        
        try:
            import torch
            self.has_cuda = torch.cuda.is_available()
        except ImportError:
            self.has_cuda = False
    
    def __enter__(self):
        self.start_memory_mb = self.get_memory_usage()
        return self
    
    def __exit__(self, *args):
        current = self.get_memory_usage()
        if current > self.peak_memory_mb:
            self.peak_memory_mb = current
    
    def get_memory_usage(self) -> float:
        """Get current memory usage in MB"""
        if self.has_cuda:
            import torch
            return torch.cuda.memory_allocated() / (1024 ** 2)
        else:
            try:
                import psutil
                import os
                process = psutil.Process(os.getpid())
                return process.memory_info().rss / (1024 ** 2)
            except ImportError:
                return 0
    
    def update_peak(self):
        """Update peak memory if current is higher"""
        current = self.get_memory_usage()
        if current > self.peak_memory_mb:
            self.peak_memory_mb = current
    
    def get_peak_memory(self) -> float:
        """Get peak memory usage in MB"""
        return self.peak_memory_mb


class Benchmark:
    """Benchmark runner for measuring performance"""
    
    def __init__(self, warmup_iterations: int = 5):
        self.warmup_iterations = warmup_iterations
        self.results = []
    
    def run(self, 
            func: Callable,
            iterations: int = 100,
            name: str = None,
            track_memory: bool = True,
            **kwargs) -> BenchmarkResult:
        """
        Run benchmark on a function
        
        Args:
            func: Function to benchmark
            iterations: Number of iterations
            name: Name for the benchmark
            track_memory: Whether to track memory usage
            **kwargs: Arguments to pass to the function
        """
        if name is None:
            name = func.__name__
        
        print(f"\nRunning benchmark: {name}")
        print(f"Warmup iterations: {self.warmup_iterations}")
        print(f"Test iterations: {iterations}")
        
        # Warmup
        print("Warming up...")
        for _ in range(self.warmup_iterations):
            func(**kwargs)
        
        # Benchmark
        times = []
        memory_tracker = MemoryTracker() if track_memory else None
        
        print("Running benchmark...")
        for i in range(iterations):
            if track_memory:
                memory_tracker.__enter__()
            
            start = time.perf_counter()
            func(**kwargs)
            end = time.perf_counter()
            
            elapsed = end - start
            times.append(elapsed)
            
            if track_memory:
                memory_tracker.update_peak()
                memory_tracker.__exit__()
            
            # Progress indicator
            if (i + 1) % max(1, iterations // 10) == 0:
                print(f"  Progress: {i + 1}/{iterations} ({(i + 1) / iterations * 100:.1f}%)")
        
        # Calculate statistics
        total_time = sum(times)
        avg_time = statistics.mean(times)
        min_time = min(times)
        max_time = max(times)
        median_time = statistics.median(times)
        std_dev = statistics.stdev(times) if len(times) > 1 else 0
        throughput = iterations / total_time
        
        result = BenchmarkResult(
            name=name,
            iterations=iterations,
            total_time=total_time,
            avg_time=avg_time,
            min_time=min_time,
            max_time=max_time,
            median_time=median_time,
            std_dev=std_dev,
            throughput=throughput,
            memory_peak_mb=memory_tracker.get_peak_memory() if track_memory else 0,
            timestamp=datetime.now().isoformat(),
            metadata=kwargs
        )
        
        self.results.append(result)
        self.print_result(result)
        
        return result
    
    def print_result(self, result: BenchmarkResult):
        """Print benchmark result"""
        print(f"\n{result.name} Results:")
        print(f"  Total time: {result.total_time:.4f} s")
        print(f"  Average time: {result.avg_time * 1000:.2f} ms")
        print(f"  Min time: {result.min_time * 1000:.2f} ms")
        print(f"  Max time: {result.max_time * 1000:.2f} ms")
        print(f"  Median time: {result.median_time * 1000:.2f} ms")
        print(f"  Std dev: {result.std_dev * 1000:.2f} ms")
        print(f"  Throughput: {result.throughput:.2f} iter/s")
        if result.memory_peak_mb > 0:
            print(f"  Peak memory: {result.memory_peak_mb:.2f} MB")
    
    def save_results(self, output_file: str):
        """Save all results to JSON"""
        import os
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump([r.to_dict() for r in self.results], f, indent=2)
        
        print(f"\n✓ Results saved to: {output_file}")
    
    def compare_results(self, baseline_name: str, target_name: str):
        """Compare two benchmark results"""
        baseline = next((r for r in self.results if r.name == baseline_name), None)
        target = next((r for r in self.results if r.name == target_name), None)
        
        if not baseline or not target:
            print(f"Could not find results for comparison")
            return
        
        speedup = baseline.avg_time / target.avg_time
        memory_ratio = target.memory_peak_mb / baseline.memory_peak_mb if baseline.memory_peak_mb > 0 else 0
        
        print(f"\nComparison: {target_name} vs {baseline_name}")
        print(f"  Speedup: {speedup:.2f}x")
        print(f"  Time improvement: {(1 - 1/speedup) * 100:.1f}%")
        print(f"  Memory ratio: {memory_ratio:.2f}x")


def benchmark_decorator(iterations: int = 100, warmup: int = 5):
    """Decorator for benchmarking functions"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            bench = Benchmark(warmup_iterations=warmup)
            result = bench.run(func, iterations=iterations, *args, **kwargs)
            return result
        return wrapper
    return decorator


class GPUBenchmark:
    """GPU-specific benchmarking utilities"""
    
    def __init__(self):
        try:
            import torch
            self.torch = torch
            self.has_cuda = torch.cuda.is_available()
        except ImportError:
            self.torch = None
            self.has_cuda = False
    
    def get_gpu_stats(self) -> Dict[str, Any]:
        """Get current GPU statistics"""
        if not self.has_cuda:
            return {}
        
        stats = {}
        for i in range(self.torch.cuda.device_count()):
            stats[f"gpu_{i}"] = {
                "name": self.torch.cuda.get_device_name(i),
                "memory_allocated_mb": self.torch.cuda.memory_allocated(i) / (1024 ** 2),
                "memory_reserved_mb": self.torch.cuda.memory_reserved(i) / (1024 ** 2),
                "memory_total_mb": self.torch.cuda.get_device_properties(i).total_memory / (1024 ** 2),
            }
        
        return stats
    
    def reset_peak_memory_stats(self):
        """Reset peak memory statistics"""
        if self.has_cuda:
            self.torch.cuda.reset_peak_memory_stats()
    
    def get_max_memory_allocated(self, device: int = 0) -> float:
        """Get max memory allocated in MB"""
        if self.has_cuda:
            return self.torch.cuda.max_memory_allocated(device) / (1024 ** 2)
        return 0


if __name__ == "__main__":
    # Example usage
    def example_function(sleep_time=0.01):
        time.sleep(sleep_time)
    
    # Simple timing
    with Timer("Example timer"):
        example_function(0.1)
    
    # Benchmark
    bench = Benchmark(warmup_iterations=2)
    result = bench.run(example_function, iterations=10, name="Example benchmark", sleep_time=0.01)
    
    # Save results
    bench.save_results("results/example_benchmark.json")

