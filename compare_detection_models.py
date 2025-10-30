#!/usr/bin/env python3
"""
So sánh hiệu năng các model nhận diện vật thể
Test tất cả YOLOv8 models (n/s/m/l/x) và so sánh kết quả
"""

import cv2
import torch
import time
import argparse
import sys
import os
from pathlib import Path
import json
from tabulate import tabulate
import psutil

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from utils.metrics import MetricsCollector


class ModelComparison:
    """So sánh nhiều models cùng lúc"""
    
    def __init__(self, video_path, device="cuda", conf_threshold=0.5):
        self.video_path = video_path
        self.device = device if torch.cuda.is_available() else "cpu"
        self.conf_threshold = conf_threshold
        self.results = {}
        
        print("="*70)
        print("  SO SÁNH HIỆU NĂNG CÁC MODEL NHẬN DIỆN VẬT THỂ")
        print("="*70)
        print(f"\nVideo: {video_path}")
        print(f"Device: {self.device}")
        print(f"Confidence Threshold: {conf_threshold}")
        print("="*70)
    
    def test_model(self, model_name, max_frames=300):
        """Test một model"""
        print(f"\n{'='*70}")
        print(f"Testing: {model_name}")
        print(f"{'='*70}")
        
        try:
            from ultralytics import YOLO
            
            # Load model
            print(f"Loading model...")
            start_load = time.time()
            model = YOLO(model_name)
            if self.device == "cuda":
                model.to(self.device)
            load_time = time.time() - start_load
            print(f"✓ Loaded in {load_time:.2f}s")
            
            # Warmup
            print("Warming up...")
            dummy_img = torch.zeros((1, 3, 640, 640))
            if self.device == "cuda":
                dummy_img = dummy_img.cuda()
            for _ in range(5):
                _ = model(dummy_img, verbose=False)
            print("✓ Warmup complete")
            
            # Open video
            cap = cv2.VideoCapture(self.video_path)
            if not cap.isOpened():
                print(f"✗ Cannot open video")
                return None
            
            # Get video properties
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            # Metrics
            frame_times = []
            total_detections = 0
            confidences = []
            
            # Memory before
            if self.device == "cuda":
                torch.cuda.reset_peak_memory_stats()
                mem_before = torch.cuda.memory_allocated() / 1024**2
            else:
                process = psutil.Process()
                mem_before = process.memory_info().rss / 1024**2
            
            frame_count = 0
            print(f"\nProcessing frames (max {max_frames})...")
            
            while frame_count < max_frames:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Inference
                start = time.time()
                results = model(frame, conf=self.conf_threshold, verbose=False)
                frame_time = time.time() - start
                
                frame_times.append(frame_time)
                
                # Count detections
                result = results[0]
                if result.boxes is not None:
                    num_boxes = len(result.boxes)
                    total_detections += num_boxes
                    
                    # Track confidences
                    for box in result.boxes:
                        confidences.append(float(box.conf[0]))
                
                frame_count += 1
                
                # Progress
                if frame_count % 50 == 0:
                    print(f"  Processed {frame_count}/{max_frames} frames...")
            
            cap.release()
            
            # Memory after
            if self.device == "cuda":
                mem_peak = torch.cuda.max_memory_allocated() / 1024**2
                mem_used = mem_peak - mem_before
            else:
                mem_after = process.memory_info().rss / 1024**2
                mem_used = mem_after - mem_before
            
            # Calculate statistics
            import statistics
            
            avg_frame_time = statistics.mean(frame_times) if frame_times else 0
            min_frame_time = min(frame_times) if frame_times else 0
            max_frame_time = max(frame_times) if frame_times else 0
            
            avg_fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
            max_fps = 1.0 / min_frame_time if min_frame_time > 0 else 0
            min_fps = 1.0 / max_frame_time if max_frame_time > 0 else 0
            
            avg_detections = total_detections / frame_count if frame_count > 0 else 0
            avg_confidence = statistics.mean(confidences) if confidences else 0
            
            # Get model size
            model_path = Path(model.model_path if hasattr(model, 'model_path') else model_name)
            if model_path.exists():
                model_size_mb = model_path.stat().st_size / 1024**2
            else:
                model_size_mb = 0
            
            # Store results
            result_data = {
                "model": model_name,
                "frames_processed": frame_count,
                "avg_fps": avg_fps,
                "min_fps": min_fps,
                "max_fps": max_fps,
                "avg_frame_time_ms": avg_frame_time * 1000,
                "total_detections": total_detections,
                "avg_detections_per_frame": avg_detections,
                "avg_confidence": avg_confidence,
                "memory_used_mb": mem_used,
                "model_size_mb": model_size_mb,
                "load_time_s": load_time,
            }
            
            print(f"\n✓ Completed: {model_name}")
            print(f"  Avg FPS: {avg_fps:.1f}")
            print(f"  Avg Detections/Frame: {avg_detections:.2f}")
            print(f"  Memory: {mem_used:.1f} MB")
            
            return result_data
            
        except Exception as e:
            print(f"✗ Error testing {model_name}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def compare_models(self, models, max_frames=300):
        """So sánh nhiều models"""
        print(f"\n{'='*70}")
        print(f"BẮT ĐẦU SO SÁNH {len(models)} MODELS")
        print(f"{'='*70}\n")
        
        results = []
        
        for i, model_name in enumerate(models, 1):
            print(f"\n[{i}/{len(models)}] Testing {model_name}...")
            
            result = self.test_model(model_name, max_frames)
            if result:
                results.append(result)
                self.results[model_name] = result
            
            # Clean up GPU memory
            if self.device == "cuda":
                torch.cuda.empty_cache()
            
            # Small delay between tests
            time.sleep(1)
        
        return results
    
    def print_comparison_table(self, results):
        """In bảng so sánh"""
        if not results:
            print("No results to display")
            return
        
        print(f"\n{'='*70}")
        print("KẾT QUẢ SO SÁNH")
        print(f"{'='*70}\n")
        
        # Prepare table data
        headers = [
            "Model",
            "Size (MB)",
            "FPS",
            "Latency (ms)",
            "Detections/Frame",
            "Confidence",
            "Memory (MB)"
        ]
        
        table_data = []
        for r in results:
            row = [
                r["model"].replace(".pt", ""),
                f"{r['model_size_mb']:.1f}",
                f"{r['avg_fps']:.1f}",
                f"{r['avg_frame_time_ms']:.1f}",
                f"{r['avg_detections_per_frame']:.2f}",
                f"{r['avg_confidence']:.3f}",
                f"{r['memory_used_mb']:.1f}"
            ]
            table_data.append(row)
        
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
        
        # Find best performers
        print(f"\n{'='*70}")
        print("ĐÁNH GIÁ")
        print(f"{'='*70}\n")
        
        # Best FPS
        best_fps = max(results, key=lambda x: x['avg_fps'])
        print(f"🏆 NHANH NHẤT: {best_fps['model']} - {best_fps['avg_fps']:.1f} FPS")
        
        # Best accuracy (highest confidence)
        best_conf = max(results, key=lambda x: x['avg_confidence'])
        print(f"🎯 CHÍNH XÁC NHẤT: {best_conf['model']} - {best_conf['avg_confidence']:.3f} confidence")
        
        # Most detections
        best_det = max(results, key=lambda x: x['avg_detections_per_frame'])
        print(f"🔍 PHÁT HIỆN NHIỀU NHẤT: {best_det['model']} - {best_det['avg_detections_per_frame']:.2f} objects/frame")
        
        # Least memory
        least_mem = min(results, key=lambda x: x['memory_used_mb'])
        print(f"💾 ÍT BỘ NHỚ NHẤT: {least_mem['model']} - {least_mem['memory_used_mb']:.1f} MB")
        
        # Recommendations
        print(f"\n{'='*70}")
        print("KHUYẾN NGHỊ")
        print(f"{'='*70}\n")
        
        # Sort by FPS for realtime
        sorted_fps = sorted(results, key=lambda x: x['avg_fps'], reverse=True)
        print("📹 CHO REALTIME (FPS cao):")
        for r in sorted_fps[:3]:
            fps_rating = "✅" if r['avg_fps'] >= 30 else "⚠️"
            print(f"  {fps_rating} {r['model']}: {r['avg_fps']:.1f} FPS")
        
        print("\n🎯 CHO CHÍNH XÁC CAO (Confidence):")
        sorted_conf = sorted(results, key=lambda x: x['avg_confidence'], reverse=True)
        for r in sorted_conf[:3]:
            print(f"  • {r['model']}: {r['avg_confidence']:.3f}")
        
        print("\n⚖️ CÂN BẰNG TỐT NHẤT:")
        # Calculate balance score: normalize FPS and confidence then average
        for r in results:
            max_fps_val = max(x['avg_fps'] for x in results)
            max_conf_val = max(x['avg_confidence'] for x in results)
            r['balance_score'] = (
                (r['avg_fps'] / max_fps_val) * 0.5 + 
                (r['avg_confidence'] / max_conf_val) * 0.5
            )
        
        sorted_balance = sorted(results, key=lambda x: x['balance_score'], reverse=True)
        for r in sorted_balance[:3]:
            print(f"  ⭐ {r['model']}: FPS={r['avg_fps']:.1f}, Conf={r['avg_confidence']:.3f}")
    
    def save_results(self, results, output_file="results/model_comparison.json"):
        """Lưu kết quả"""
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Add metadata
        data = {
            "video": self.video_path,
            "device": self.device,
            "conf_threshold": self.conf_threshold,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "results": results
        }
        
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"\n✓ Kết quả đã lưu: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="So sánh các model nhận diện vật thể")
    parser.add_argument("--video", required=True, help="Đường dẫn video")
    parser.add_argument("--models", nargs="+", 
                       default=["yolov8n.pt", "yolov8s.pt", "yolov8m.pt"],
                       help="Danh sách models cần test")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--conf", type=float, default=0.5, help="Confidence threshold")
    parser.add_argument("--max-frames", type=int, default=300, 
                       help="Số frames tối đa để test mỗi model")
    parser.add_argument("--save", action="store_true", help="Lưu kết quả JSON")
    parser.add_argument("--output", default="results/model_comparison.json",
                       help="File output")
    
    args = parser.parse_args()
    
    # Verify video exists
    if not os.path.exists(args.video):
        print(f"Error: Video không tồn tại: {args.video}")
        sys.exit(1)
    
    # Create comparison
    comparison = ModelComparison(
        video_path=args.video,
        device=args.device,
        conf_threshold=args.conf
    )
    
    # Run comparison
    results = comparison.compare_models(args.models, max_frames=args.max_frames)
    
    # Print results
    comparison.print_comparison_table(results)
    
    # Save results
    if args.save:
        comparison.save_results(results, args.output)
    
    print(f"\n{'='*70}")
    print("HOÀN THÀNH SO SÁNH")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()

