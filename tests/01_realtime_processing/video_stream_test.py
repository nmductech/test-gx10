#!/usr/bin/env python3
"""
Video Stream Real-Time Processing Test for ASUS GX10
Tests real-time video processing with pre-recorded videos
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


class VideoStreamTest:
    """Real-time video stream processing test"""
    
    def __init__(self, model_name="yolov8n", device="cuda"):
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"
        self.model = None
        self.metrics = MetricsCollector("Video Stream Processing")
        
        print(f"Initializing Video Stream Test")
        print(f"  Model: {model_name}")
        print(f"  Device: {self.device}")
    
    def load_model(self):
        """Load YOLO model"""
        print("\nLoading model...")
        try:
            from ultralytics import YOLO
            self.model = YOLO(self.model_name)
            
            if self.device == "cuda":
                self.model.to(self.device)
            
            print(f"✓ Model loaded successfully")
            
            # Warmup
            print("Warming up...")
            dummy_img = torch.zeros((1, 3, 640, 640))
            if self.device == "cuda":
                dummy_img = dummy_img.cuda()
            for _ in range(5):
                _ = self.model(dummy_img, verbose=False)
            print("✓ Warmup complete")
            
        except ImportError:
            print("Error: ultralytics not installed. Run: pip install ultralytics")
            sys.exit(1)
    
    def process_video(self, video_path, save_output=False, output_path=None):
        """
        Process video file with real-time inference
        
        Args:
            video_path: Path to input video
            save_output: Whether to save annotated video
            output_path: Path for output video (if save_output=True)
        """
        if not os.path.exists(video_path):
            print(f"Error: Video file not found: {video_path}")
            return
        
        print(f"\nProcessing video: {video_path}")
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"Error: Could not open video")
            return
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video info:")
        print(f"  Resolution: {width}x{height}")
        print(f"  FPS: {fps}")
        print(f"  Total frames: {total_frames}")
        print(f"  Duration: {total_frames/fps:.1f}s")
        
        # Setup output video writer if needed
        out = None
        if save_output:
            if output_path is None:
                output_path = "results/01_realtime/output_annotated.mp4"
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            print(f"  Output: {output_path}")
        
        print("\nPress 'q' to quit early\n")
        
        self.metrics.start()
        frame_count = 0
        start_time = time.time()
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Inference
                frame_start = time.time()
                results = self.model(frame, verbose=False)
                frame_time = time.time() - frame_start
                
                self.metrics.record_frame(frame_time)
                
                # Annotate frame
                annotated_frame = results[0].plot()
                
                # Add stats overlay
                current_fps = 1.0 / frame_time if frame_time > 0 else 0
                cv2.putText(annotated_frame, f"FPS: {current_fps:.1f}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Frame: {frame_count}/{total_frames}", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Latency: {frame_time*1000:.1f}ms", (10, 110),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # Show frame
                cv2.imshow('ASUS GX10 - Video Stream Processing', annotated_frame)
                
                # Save frame if requested
                if out is not None:
                    out.write(annotated_frame)
                
                frame_count += 1
                
                # Progress update
                if frame_count % 30 == 0:
                    progress = (frame_count / total_frames) * 100
                    metrics = self.metrics.get_current_metrics()
                    print(f"Progress: {progress:.1f}% | FPS: {metrics.fps:.1f} | "
                          f"Latency: {metrics.latency_ms:.1f}ms")
                
                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\nTest stopped by user")
                    break
        
        finally:
            cap.release()
            if out is not None:
                out.release()
            cv2.destroyAllWindows()
        
        # Results
        elapsed = time.time() - start_time
        print(f"\n{'='*60}")
        print(f"Processing completed!")
        print(f"  Frames processed: {frame_count}/{total_frames}")
        print(f"  Processing time: {elapsed:.2f}s")
        print(f"  Processing speed: {frame_count/elapsed:.1f} FPS")
        print(f"  Speedup vs real-time: {(frame_count/fps)/elapsed:.2f}x")
        print(f"{'='*60}")
        
        self.metrics.print_summary()
        self.evaluate_performance(fps)
        
        if save_output:
            print(f"\n✓ Annotated video saved to: {output_path}")
        
        return self.metrics.get_summary()
    
    def evaluate_performance(self, video_fps):
        """Evaluate performance"""
        summary = self.metrics.get_summary()
        
        print(f"\n{'='*60}")
        print("PERFORMANCE EVALUATION")
        print(f"{'='*60}")
        
        if 'fps' in summary:
            processing_fps = summary['fps']['avg']
            realtime_capable = processing_fps >= video_fps
            
            print(f"\nProcessing Speed:")
            print(f"  Video FPS: {video_fps}")
            print(f"  Processing FPS: {processing_fps:.1f}")
            print(f"  Speedup: {processing_fps/video_fps:.2f}x")
            
            if realtime_capable:
                print(f"  Result: ✓ REAL-TIME CAPABLE")
                if processing_fps >= video_fps * 2:
                    print(f"         ✓ Can process 2x real-time speed!")
            else:
                print(f"  Result: ✗ NOT REAL-TIME (slower than video FPS)")
        
        if 'latency' in summary:
            print(f"\nLatency:")
            print(f"  Average: {summary['latency']['avg_ms']:.2f}ms")
            print(f"  Min: {summary['latency']['min_ms']:.2f}ms")
            print(f"  Max: {summary['latency']['max_ms']:.2f}ms")
            print(f"  Std Dev: {summary['latency']['std_dev_ms']:.2f}ms")
        
        if 'memory' in summary:
            print(f"\nMemory:")
            print(f"  Peak: {summary['memory']['peak_mb']:.2f}MB")
        
        print(f"{'='*60}\n")
    
    def save_results(self, output_dir="results/01_realtime"):
        """Save results"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/video_stream_{timestamp}.json"
        self.metrics.save_metrics(output_file)


def main():
    parser = argparse.ArgumentParser(description="Video Stream Processing Test")
    parser.add_argument("--video", required=True, help="Path to input video")
    parser.add_argument("--model", default="yolov8n.pt", help="Model to use")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"], help="Device")
    parser.add_argument("--save-output", action="store_true", help="Save annotated video")
    parser.add_argument("--output", help="Output video path")
    parser.add_argument("--save-metrics", action="store_true", help="Save metrics")
    
    args = parser.parse_args()
    
    test = VideoStreamTest(model_name=args.model, device=args.device)
    test.load_model()
    test.process_video(args.video, save_output=args.save_output, output_path=args.output)
    
    if args.save_metrics:
        test.save_results()


if __name__ == "__main__":
    main()

