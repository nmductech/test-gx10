#!/usr/bin/env python3
"""
Object Detection Test for ASUS GX10
Tests object detection accuracy and performance on videos
"""

import cv2
import torch
import time
import argparse
import sys
import os
from pathlib import Path
import json

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.metrics import MetricsCollector


class ObjectDetectionTest:
    """Object detection test with accuracy metrics"""
    
    def __init__(self, model_name="yolov8m", device="cuda", conf_threshold=0.5):
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"
        self.conf_threshold = conf_threshold
        self.model = None
        self.metrics = MetricsCollector("Object Detection")
        
        print(f"Object Detection Test")
        print(f"  Model: {model_name}")
        print(f"  Device: {self.device}")
        print(f"  Confidence Threshold: {conf_threshold}")
    
    def load_model(self):
        """Load YOLO detection model"""
        print("\nLoading model...")
        try:
            from ultralytics import YOLO
            self.model = YOLO(self.model_name)
            
            if self.device == "cuda":
                self.model.to(self.device)
            
            print("✓ Model loaded successfully")
            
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
    
    def detect_video(self, video_path, save_output=False):
        """
        Run object detection on video
        
        Args:
            video_path: Path to video file
            save_output: Whether to save annotated video
        """
        if not os.path.exists(video_path):
            print(f"Error: Video not found: {video_path}")
            return
        
        print(f"\nProcessing video: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print("Error: Could not open video")
            return
        
        # Video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video: {width}x{height} @ {fps}FPS, {total_frames} frames")
        
        # Output video writer
        out = None
        if save_output:
            output_path = "results/02_video_analytics/detection_output.mp4"
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            print(f"Output: {output_path}")
        
        self.metrics.start()
        frame_count = 0
        detection_stats = {
            "total_detections": 0,
            "detections_per_class": {},
            "avg_confidence": [],
        }
        
        print("\nProcessing frames...\n")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Detect
                frame_start = time.time()
                results = self.model(frame, conf=self.conf_threshold, verbose=False)
                frame_time = time.time() - frame_start
                
                self.metrics.record_frame(frame_time)
                
                # Process results
                result = results[0]
                boxes = result.boxes
                
                if boxes is not None and len(boxes) > 0:
                    detection_stats["total_detections"] += len(boxes)
                    
                    for box in boxes:
                        # Class name
                        cls_id = int(box.cls[0])
                        cls_name = result.names[cls_id]
                        confidence = float(box.conf[0])
                        
                        # Track per-class detections
                        if cls_name not in detection_stats["detections_per_class"]:
                            detection_stats["detections_per_class"][cls_name] = 0
                        detection_stats["detections_per_class"][cls_name] += 1
                        
                        # Track confidence
                        detection_stats["avg_confidence"].append(confidence)
                
                # Annotate
                annotated_frame = result.plot()
                
                # Stats overlay
                current_fps = 1.0 / frame_time if frame_time > 0 else 0
                cv2.putText(annotated_frame, f"FPS: {current_fps:.1f}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Objects: {len(boxes) if boxes is not None else 0}", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # Show
                cv2.imshow('Object Detection', annotated_frame)
                
                if out is not None:
                    out.write(annotated_frame)
                
                frame_count += 1
                
                # Progress
                if frame_count % 30 == 0:
                    progress = (frame_count / total_frames) * 100
                    print(f"Progress: {progress:.1f}% ({frame_count}/{total_frames})")
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\nStopped by user")
                    break
        
        finally:
            cap.release()
            if out is not None:
                out.release()
            cv2.destroyAllWindows()
        
        # Calculate statistics
        if detection_stats["avg_confidence"]:
            import statistics
            detection_stats["avg_confidence_value"] = statistics.mean(detection_stats["avg_confidence"])
            detection_stats.pop("avg_confidence")  # Remove list, keep average
        else:
            detection_stats["avg_confidence_value"] = 0.0
        
        detection_stats["avg_detections_per_frame"] = detection_stats["total_detections"] / frame_count if frame_count > 0 else 0
        
        # Print results
        self.print_results(frame_count, detection_stats)
        
        return {
            "metrics": self.metrics.get_summary(),
            "detection_stats": detection_stats
        }
    
    def print_results(self, frame_count, detection_stats):
        """Print detection results"""
        print(f"\n{'='*60}")
        print("DETECTION RESULTS")
        print(f"{'='*60}")
        
        print(f"\nFrames Processed: {frame_count}")
        print(f"Total Detections: {detection_stats['total_detections']}")
        print(f"Avg Detections/Frame: {detection_stats['avg_detections_per_frame']:.2f}")
        print(f"Avg Confidence: {detection_stats['avg_confidence_value']:.3f}")
        
        print(f"\nDetections by Class:")
        sorted_classes = sorted(detection_stats['detections_per_class'].items(), 
                               key=lambda x: x[1], reverse=True)
        for cls_name, count in sorted_classes:
            percentage = (count / detection_stats['total_detections']) * 100
            print(f"  {cls_name}: {count} ({percentage:.1f}%)")
        
        print(f"\n{'='*60}")
        
        # Performance metrics
        self.metrics.print_summary()
        
        # Evaluation
        self.evaluate_performance()
    
    def evaluate_performance(self):
        """Evaluate detection performance"""
        summary = self.metrics.get_summary()
        
        print(f"\n{'='*60}")
        print("PERFORMANCE EVALUATION")
        print(f"{'='*60}")
        
        if 'fps' in summary:
            avg_fps = summary['fps']['avg']
            print(f"\nProcessing Speed:")
            print(f"  Average FPS: {avg_fps:.1f}")
            
            if avg_fps >= 40:
                print(f"  Rating: ✓ EXCELLENT (≥40 FPS)")
            elif avg_fps >= 20:
                print(f"  Rating: ✓ GOOD (≥20 FPS)")
            elif avg_fps >= 10:
                print(f"  Rating: ⚠ FAIR (≥10 FPS)")
            else:
                print(f"  Rating: ✗ POOR (<10 FPS)")
        
        if 'memory' in summary:
            print(f"\nMemory Usage:")
            print(f"  Peak: {summary['memory']['peak_mb']:.2f}MB")
        
        print(f"{'='*60}\n")
    
    def save_results(self, results, output_dir="results/02_video_analytics"):
        """Save results to JSON"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/object_detection_{timestamp}.json"
        
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"✓ Results saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Object Detection Test")
    parser.add_argument("--video", required=True, help="Path to video file")
    parser.add_argument("--model", default="yolov8m.pt", help="Model to use")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--conf", type=float, default=0.5, help="Confidence threshold")
    parser.add_argument("--save-output", action="store_true", help="Save annotated video")
    parser.add_argument("--save-results", action="store_true", help="Save results JSON")
    
    args = parser.parse_args()
    
    test = ObjectDetectionTest(
        model_name=args.model,
        device=args.device,
        conf_threshold=args.conf
    )
    
    test.load_model()
    results = test.detect_video(args.video, save_output=args.save_output)
    
    if args.save_results:
        test.save_results(results)


if __name__ == "__main__":
    main()

