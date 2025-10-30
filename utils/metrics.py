#!/usr/bin/env python3
"""
Metrics Collection and Analysis for ASUS GX10 Testing
"""

import time
import json
from typing import List, Dict, Any
from dataclasses import dataclass, asdict, field
from datetime import datetime
import statistics


@dataclass
class PerformanceMetrics:
    """Performance metrics for a test run"""
    test_name: str
    timestamp: str
    
    # Timing metrics
    latency_ms: float = 0.0
    throughput: float = 0.0  # items/second
    fps: float = 0.0
    
    # Memory metrics
    memory_used_mb: float = 0.0
    memory_peak_mb: float = 0.0
    memory_total_mb: float = 0.0
    
    # GPU metrics
    gpu_utilization: float = 0.0
    gpu_memory_used_mb: float = 0.0
    gpu_temperature_c: float = 0.0
    gpu_power_watts: float = 0.0
    
    # Quality metrics
    accuracy: float = 0.0
    precision: float = 0.0
    recall: float = 0.0
    f1_score: float = 0.0
    
    # Additional metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self):
        return asdict(self)


class MetricsCollector:
    """Collect and aggregate metrics during testing"""
    
    def __init__(self, test_name: str):
        self.test_name = test_name
        self.metrics_history: List[PerformanceMetrics] = []
        self.start_time = None
        self.frame_times = []
        
        try:
            import torch
            self.has_cuda = torch.cuda.is_available()
            self.torch = torch
        except ImportError:
            self.has_cuda = False
            self.torch = None
    
    def start(self):
        """Start metrics collection"""
        self.start_time = time.time()
        if self.has_cuda:
            self.torch.cuda.reset_peak_memory_stats()
    
    def record_frame(self, frame_time: float):
        """Record frame processing time"""
        self.frame_times.append(frame_time)
    
    def get_current_metrics(self, **kwargs) -> PerformanceMetrics:
        """Get current metrics snapshot"""
        metrics = PerformanceMetrics(
            test_name=self.test_name,
            timestamp=datetime.now().isoformat()
        )
        
        # Calculate timing metrics
        if self.frame_times:
            avg_frame_time = statistics.mean(self.frame_times)
            metrics.latency_ms = avg_frame_time * 1000
            metrics.fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
            metrics.throughput = len(self.frame_times) / (time.time() - self.start_time)
        
        # Memory metrics
        if self.has_cuda:
            device = 0  # Primary GPU
            metrics.gpu_memory_used_mb = self.torch.cuda.memory_allocated(device) / (1024 ** 2)
            metrics.memory_peak_mb = self.torch.cuda.max_memory_allocated(device) / (1024 ** 2)
            metrics.memory_total_mb = self.torch.cuda.get_device_properties(device).total_memory / (1024 ** 2)
        
        # Try to get GPU stats from nvidia-smi
        try:
            import subprocess
            result = subprocess.run(
                ['nvidia-smi', '--query-gpu=utilization.gpu,temperature.gpu,power.draw', 
                 '--format=csv,noheader,nounits'],
                capture_output=True, text=True, timeout=2
            )
            if result.returncode == 0:
                parts = result.stdout.strip().split(',')
                if len(parts) >= 3:
                    metrics.gpu_utilization = float(parts[0].strip())
                    metrics.gpu_temperature_c = float(parts[1].strip())
                    metrics.gpu_power_watts = float(parts[2].strip())
        except (subprocess.SubprocessError, FileNotFoundError, ValueError):
            pass
        
        # Add any additional metadata
        metrics.metadata.update(kwargs)
        
        return metrics
    
    def record_metrics(self, **kwargs) -> PerformanceMetrics:
        """Record a metrics snapshot"""
        metrics = self.get_current_metrics(**kwargs)
        self.metrics_history.append(metrics)
        return metrics
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics of all recorded metrics"""
        if not self.metrics_history:
            return {}
        
        summary = {
            "test_name": self.test_name,
            "num_samples": len(self.metrics_history),
            "duration_seconds": time.time() - self.start_time if self.start_time else 0,
        }
        
        # Aggregate latency
        latencies = [m.latency_ms for m in self.metrics_history if m.latency_ms > 0]
        if latencies:
            summary["latency"] = {
                "avg_ms": statistics.mean(latencies),
                "min_ms": min(latencies),
                "max_ms": max(latencies),
                "median_ms": statistics.median(latencies),
                "std_dev_ms": statistics.stdev(latencies) if len(latencies) > 1 else 0,
            }
        
        # Aggregate FPS
        fps_values = [m.fps for m in self.metrics_history if m.fps > 0]
        if fps_values:
            summary["fps"] = {
                "avg": statistics.mean(fps_values),
                "min": min(fps_values),
                "max": max(fps_values),
                "median": statistics.median(fps_values),
            }
        
        # Memory stats
        memory_values = [m.memory_peak_mb for m in self.metrics_history if m.memory_peak_mb > 0]
        if memory_values:
            summary["memory"] = {
                "peak_mb": max(memory_values),
                "avg_mb": statistics.mean(memory_values),
            }
        
        # GPU stats
        gpu_util = [m.gpu_utilization for m in self.metrics_history if m.gpu_utilization > 0]
        if gpu_util:
            summary["gpu"] = {
                "avg_utilization": statistics.mean(gpu_util),
                "avg_temperature_c": statistics.mean([m.gpu_temperature_c for m in self.metrics_history if m.gpu_temperature_c > 0]),
                "avg_power_watts": statistics.mean([m.gpu_power_watts for m in self.metrics_history if m.gpu_power_watts > 0]),
            }
        
        return summary
    
    def save_metrics(self, output_file: str):
        """Save metrics to JSON file"""
        import os
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        data = {
            "summary": self.get_summary(),
            "metrics_history": [m.to_dict() for m in self.metrics_history]
        }
        
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"✓ Metrics saved to: {output_file}")
    
    def print_summary(self):
        """Print metrics summary"""
        summary = self.get_summary()
        
        print(f"\n{'='*60}")
        print(f"METRICS SUMMARY: {self.test_name}")
        print(f"{'='*60}")
        print(f"Samples: {summary.get('num_samples', 0)}")
        print(f"Duration: {summary.get('duration_seconds', 0):.2f} seconds")
        
        if 'latency' in summary:
            print(f"\nLatency:")
            print(f"  Average: {summary['latency']['avg_ms']:.2f} ms")
            print(f"  Min: {summary['latency']['min_ms']:.2f} ms")
            print(f"  Max: {summary['latency']['max_ms']:.2f} ms")
            print(f"  Median: {summary['latency']['median_ms']:.2f} ms")
            print(f"  Std Dev: {summary['latency']['std_dev_ms']:.2f} ms")
        
        if 'fps' in summary:
            print(f"\nFPS:")
            print(f"  Average: {summary['fps']['avg']:.2f}")
            print(f"  Min: {summary['fps']['min']:.2f}")
            print(f"  Max: {summary['fps']['max']:.2f}")
            print(f"  Median: {summary['fps']['median']:.2f}")
        
        if 'memory' in summary:
            print(f"\nMemory:")
            print(f"  Peak: {summary['memory']['peak_mb']:.2f} MB")
            print(f"  Average: {summary['memory']['avg_mb']:.2f} MB")
        
        if 'gpu' in summary:
            print(f"\nGPU:")
            print(f"  Avg Utilization: {summary['gpu']['avg_utilization']:.1f}%")
            print(f"  Avg Temperature: {summary['gpu']['avg_temperature_c']:.1f}°C")
            print(f"  Avg Power: {summary['gpu']['avg_power_watts']:.1f}W")
        
        print(f"{'='*60}\n")


def calculate_fps(frame_times: List[float]) -> float:
    """Calculate FPS from list of frame times"""
    if not frame_times:
        return 0.0
    avg_time = statistics.mean(frame_times)
    return 1.0 / avg_time if avg_time > 0 else 0.0


def calculate_percentile(values: List[float], percentile: float) -> float:
    """Calculate percentile of values"""
    if not values:
        return 0.0
    sorted_values = sorted(values)
    index = int(len(sorted_values) * percentile / 100)
    return sorted_values[min(index, len(sorted_values) - 1)]


if __name__ == "__main__":
    # Example usage
    collector = MetricsCollector("Example Test")
    collector.start()
    
    # Simulate some processing
    for i in range(10):
        time.sleep(0.01)
        collector.record_frame(0.01)
    
    # Get metrics
    metrics = collector.record_metrics(iteration=10)
    
    # Print summary
    collector.print_summary()
    
    # Save to file
    collector.save_metrics("results/example_metrics.json")

