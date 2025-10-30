#!/usr/bin/env python3
"""
Real-Time Webcam Inference Test for ASUS GX10
Tests real-time object detection with webcam feed
"""

import cv2
import torch
import time
import argparse
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.metrics import MetricsCollector
from utils.benchmark import Timer


class WebcamInferenceTest:
    """Real-time webcam inference test"""
    
    def __init__(self, model_name="yolov8n", device="cuda", target_fps=30):
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"
        self.target_fps = target_fps
        self.model = None
        self.metrics = MetricsCollector("Webcam Real-Time Inference")
        
        print(f"Initializing Webcam Inference Test")
        print(f"  Model: {model_name}")
        print(f"  Device: {self.device}")
        print(f"  Target FPS: {target_fps}")
    
    def load_model(self):
        """Load YOLO model"""
        print("\nLoading model...")
        try:
            from ultralytics import YOLO
            self.model = YOLO(self.model_name)
            
            # Move to GPU if available
            if self.device == "cuda":
                self.model.to(self.device)
            
            print(f"✓ Model loaded successfully")
            
            # Warmup
            print("Warming up model...")
            dummy_img = torch.zeros((1, 3, 640, 640))
            if self.device == "cuda":
                dummy_img = dummy_img.cuda()
            for _ in range(5):
                _ = self.model(dummy_img, verbose=False)
            print("✓ Warmup complete")
            
        except ImportError:
            print("Error: ultralytics not installed. Run: pip install ultralytics")
            sys.exit(1)
    
    def run_test(self, duration_seconds=60, camera_id=0):
        """
        Run real-time inference test with webcam
        
        Args:
            duration_seconds: How long to run the test
            camera_id: Camera device ID
        """
        print(f"\nStarting webcam test (duration: {duration_seconds}s)")
        
        # Open camera
        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            print(f"Error: Could not open camera {camera_id}")
            return
        
        # Set camera resolution
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print("✓ Camera opened successfully")
        print("\nPress 'q' to quit early\n")
        
        self.metrics.start()
        start_time = time.time()
        frame_count = 0
        
        try:
            while True:
                # Check if duration exceeded
                elapsed = time.time() - start_time
                if elapsed >= duration_seconds:
                    break
                
                # Read frame
                ret, frame = cap.read()
                if not ret:
                    print("Warning: Failed to read frame")
                    continue
                
                # Inference
                frame_start = time.time()
                
                results = self.model(frame, verbose=False)
                
                frame_time = time.time() - frame_start
                self.metrics.record_frame(frame_time)
                
                # Draw results
                annotated_frame = results[0].plot()
                
                # Display stats
                current_fps = 1.0 / frame_time if frame_time > 0 else 0
                cv2.putText(annotated_frame, f"FPS: {current_fps:.1f}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Latency: {frame_time*1000:.1f}ms", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Device: {self.device.upper()}", (10, 110),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # Show frame
                cv2.imshow('ASUS GX10 - Real-Time Inference', annotated_frame)
                
                frame_count += 1
                
                # Print progress
                if frame_count % 30 == 0:
                    metrics = self.metrics.get_current_metrics()
                    print(f"Progress: {elapsed:.1f}s | FPS: {metrics.fps:.1f} | "
                          f"Latency: {metrics.latency_ms:.1f}ms | "
                          f"GPU Mem: {metrics.gpu_memory_used_mb:.1f}MB")
                
                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\nTest stopped by user")
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
        
        # Final metrics
        print(f"\n{'='*60}")
        print(f"Test completed!")
        print(f"Total frames: {frame_count}")
        print(f"Duration: {time.time() - start_time:.2f}s")
        print(f"{'='*60}")
        
        self.metrics.print_summary()
        
        # Evaluate performance
        self.evaluate_performance()
        
        return self.metrics.get_summary()
    
    def evaluate_performance(self):
        """Evaluate if performance meets targets"""
        summary = self.metrics.get_summary()
        
        print(f"\n{'='*60}")
        print("PERFORMANCE EVALUATION")
        print(f"{'='*60}")
        
        if 'fps' in summary:
            avg_fps = summary['fps']['avg']
            print(f"\nFPS Performance:")
            print(f"  Target: {self.target_fps} FPS")
            print(f"  Achieved: {avg_fps:.1f} FPS")
            
            if avg_fps >= 60:
                print(f"  Result: ✓ EXCELLENT (≥60 FPS)")
            elif avg_fps >= 30:
                print(f"  Result: ✓ GOOD (≥30 FPS)")
            elif avg_fps >= 20:
                print(f"  Result: ⚠ FAIR (≥20 FPS)")
            else:
                print(f"  Result: ✗ POOR (<20 FPS)")
        
        if 'latency' in summary:
            avg_latency = summary['latency']['avg_ms']
            print(f"\nLatency Performance:")
            print(f"  Average: {avg_latency:.2f}ms")
            
            if avg_latency <= 16:
                print(f"  Result: ✓ EXCELLENT (≤16ms, 60+ FPS capable)")
            elif avg_latency <= 33:
                print(f"  Result: ✓ GOOD (≤33ms, 30+ FPS capable)")
            else:
                print(f"  Result: ⚠ NEEDS IMPROVEMENT (>{33}ms)")
        
        if 'memory' in summary:
            peak_memory = summary['memory']['peak_mb']
            print(f"\nMemory Usage:")
            print(f"  Peak: {peak_memory:.2f}MB")
        
        if 'gpu' in summary:
            avg_util = summary['gpu'].get('avg_utilization', 0)
            print(f"\nGPU Utilization:")
            print(f"  Average: {avg_util:.1f}%")
            
            if avg_util > 90:
                print(f"  Result: GPU heavily utilized (may be bottleneck)")
            elif avg_util > 50:
                print(f"  Result: Good GPU utilization")
            else:
                print(f"  Result: Low GPU utilization (CPU bottleneck?)")
        
        print(f"{'='*60}\n")
    
    def save_results(self, output_dir="results/01_realtime"):
        """Save test results"""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/webcam_test_{timestamp}.json"
        
        self.metrics.save_metrics(output_file)
        print(f"✓ Results saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Real-Time Webcam Inference Test")
    parser.add_argument("--model", default="yolov8n.pt", help="Model to use (default: yolov8n.pt)")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"], help="Device to use")
    parser.add_argument("--duration", type=int, default=60, help="Test duration in seconds")
    parser.add_argument("--camera", type=int, default=0, help="Camera ID")
    parser.add_argument("--target-fps", type=int, default=30, help="Target FPS")
    parser.add_argument("--save", action="store_true", help="Save results to file")
    
    args = parser.parse_args()
    
    # Create and run test
    test = WebcamInferenceTest(
        model_name=args.model,
        device=args.device,
        target_fps=args.target_fps
    )
    
    test.load_model()
    test.run_test(duration_seconds=args.duration, camera_id=args.camera)
    
    if args.save:
        test.save_results()


if __name__ == "__main__":
    main()

