#!/usr/bin/env python3
"""
Quick Demo: Nhận diện vật thể nhanh
Chạy detection trên video hoặc webcam với UI đơn giản
"""

import cv2
import torch
import time
import argparse
import sys
from pathlib import Path


def print_header():
    """In header"""
    print("\n" + "="*70)
    print("  DEMO NHẬN DIỆN VẬT THỂ - YOLO")
    print("="*70 + "\n")


def check_cuda():
    """Kiểm tra CUDA"""
    cuda_available = torch.cuda.is_available()
    
    if cuda_available:
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"✓ GPU: {gpu_name}")
        print(f"✓ VRAM: {gpu_memory:.1f} GB")
    else:
        print("⚠️  GPU không khả dụng, sẽ dùng CPU (chậm hơn)")
    
    return cuda_available


def run_video_detection(video_path, model_name="yolov8m.pt", device="cuda", conf=0.5):
    """Chạy detection trên video"""
    print(f"\n{'='*70}")
    print("CẤU HÌNH")
    print(f"{'='*70}")
    print(f"Video: {video_path}")
    print(f"Model: {model_name}")
    print(f"Device: {device}")
    print(f"Confidence: {conf}")
    print(f"{'='*70}\n")
    
    # Load model
    try:
        from ultralytics import YOLO
        
        print("Đang load model...")
        model = YOLO(model_name)
        
        if device == "cuda" and torch.cuda.is_available():
            model.to("cuda")
        
        print("✓ Model đã sẵn sàng\n")
        
    except ImportError:
        print("✗ Error: Chưa cài ultralytics")
        print("Chạy: pip install ultralytics")
        sys.exit(1)
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"✗ Không thể mở video: {video_path}")
        sys.exit(1)
    
    # Get video info
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"{'='*70}")
    print("THÔNG TIN VIDEO")
    print(f"{'='*70}")
    print(f"Resolution: {width}x{height}")
    print(f"FPS: {fps}")
    print(f"Frames: {total_frames}")
    print(f"Duration: {total_frames/fps:.1f}s")
    print(f"{'='*70}\n")
    
    print("Đang xử lý video...")
    print("Nhấn 'q' để dừng\n")
    
    # Stats
    frame_count = 0
    total_time = 0
    total_detections = 0
    
    # Create window
    cv2.namedWindow('YOLO Detection', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('YOLO Detection', 1280, 720)
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Run detection
            start = time.time()
            results = model(frame, conf=conf, verbose=False)
            inference_time = time.time() - start
            
            # Get annotated frame
            result = results[0]
            annotated_frame = result.plot()
            
            # Count detections
            num_detections = len(result.boxes) if result.boxes is not None else 0
            total_detections += num_detections
            
            # Calculate FPS
            current_fps = 1.0 / inference_time if inference_time > 0 else 0
            
            # Add stats to frame
            stats_y = 30
            line_height = 40
            
            # Background for text
            overlay = annotated_frame.copy()
            cv2.rectangle(overlay, (5, 5), (400, 180), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.6, annotated_frame, 0.4, 0, annotated_frame)
            
            # Text
            cv2.putText(annotated_frame, f"FPS: {current_fps:.1f}", 
                       (15, stats_y), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(annotated_frame, f"Objects: {num_detections}", 
                       (15, stats_y + line_height), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(annotated_frame, f"Frame: {frame_count}/{total_frames}", 
                       (15, stats_y + line_height*2), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(annotated_frame, f"Model: {model_name}", 
                       (15, stats_y + line_height*3), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Show
            cv2.imshow('YOLO Detection', annotated_frame)
            
            # Stats
            frame_count += 1
            total_time += inference_time
            
            # Print progress
            if frame_count % 30 == 0:
                progress = (frame_count / total_frames) * 100
                avg_fps = frame_count / total_time
                print(f"Progress: {progress:.1f}% | FPS: {avg_fps:.1f} | Objects: {num_detections}")
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n⚠️  Dừng bởi người dùng")
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
    
    # Print summary
    print(f"\n{'='*70}")
    print("KẾT QUẢ")
    print(f"{'='*70}")
    
    if frame_count > 0:
        avg_fps = frame_count / total_time
        avg_detections = total_detections / frame_count
        
        print(f"Frames xử lý: {frame_count}/{total_frames}")
        print(f"Thời gian: {total_time:.1f}s")
        print(f"FPS trung bình: {avg_fps:.1f}")
        print(f"Detections trung bình: {avg_detections:.2f} objects/frame")
        print(f"Tổng detections: {total_detections}")
        
        # Rating
        print(f"\n{'='*70}")
        print("ĐÁNH GIÁ")
        print(f"{'='*70}")
        
        if avg_fps >= 60:
            print("🏆 XUẤT SẮC: FPS ≥ 60 - Cực kỳ smooth!")
        elif avg_fps >= 30:
            print("✅ TỐT: FPS ≥ 30 - Realtime tốt")
        elif avg_fps >= 15:
            print("⚠️  CHẤP NHẬN: FPS ≥ 15 - Realtime cơ bản")
        else:
            print("❌ YẾU: FPS < 15 - Không đủ cho realtime")
        
        print(f"{'='*70}\n")


def run_webcam_detection(camera_id=0, model_name="yolov8n.pt", device="cuda", conf=0.5, duration=30):
    """Chạy detection trên webcam"""
    print(f"\n{'='*70}")
    print("WEBCAM DETECTION")
    print(f"{'='*70}")
    print(f"Camera: {camera_id}")
    print(f"Model: {model_name}")
    print(f"Duration: {duration}s")
    print(f"{'='*70}\n")
    
    # Load model
    try:
        from ultralytics import YOLO
        
        print("Đang load model...")
        model = YOLO(model_name)
        
        if device == "cuda" and torch.cuda.is_available():
            model.to("cuda")
        
        print("✓ Model đã sẵn sàng\n")
        
    except ImportError:
        print("✗ Error: Chưa cài ultralytics")
        sys.exit(1)
    
    # Open webcam
    cap = cv2.VideoCapture(camera_id)
    if not cap.isOpened():
        print(f"✗ Không thể mở camera {camera_id}")
        print("Thử camera khác: --camera 1")
        sys.exit(1)
    
    print("✓ Webcam đã sẵn sàng")
    print(f"Nhấn 'q' để dừng (hoặc chạy {duration}s)\n")
    
    # Stats
    frame_count = 0
    start_time = time.time()
    total_inference_time = 0
    
    # Create window
    cv2.namedWindow('Webcam Detection', cv2.WINDOW_NORMAL)
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Check duration
            elapsed = time.time() - start_time
            if elapsed > duration:
                print(f"\n⏱️  Đã chạy đủ {duration}s")
                break
            
            # Detection
            inf_start = time.time()
            results = model(frame, conf=conf, verbose=False)
            inference_time = time.time() - inf_start
            
            # Annotate
            result = results[0]
            annotated_frame = result.plot()
            
            # Stats
            num_detections = len(result.boxes) if result.boxes is not None else 0
            current_fps = 1.0 / inference_time if inference_time > 0 else 0
            
            # Overlay stats
            overlay = annotated_frame.copy()
            cv2.rectangle(overlay, (5, 5), (350, 140), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.6, annotated_frame, 0.4, 0, annotated_frame)
            
            cv2.putText(annotated_frame, f"FPS: {current_fps:.1f}", 
                       (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
            cv2.putText(annotated_frame, f"Objects: {num_detections}", 
                       (15, 75), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
            cv2.putText(annotated_frame, f"Time: {elapsed:.1f}s / {duration}s", 
                       (15, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # Show
            cv2.imshow('Webcam Detection', annotated_frame)
            
            frame_count += 1
            total_inference_time += inference_time
            
            # Quit check
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n⚠️  Dừng bởi người dùng")
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
    
    # Summary
    print(f"\n{'='*70}")
    print("KẾT QUẢ WEBCAM")
    print(f"{'='*70}")
    
    if frame_count > 0:
        avg_fps = frame_count / total_inference_time
        print(f"Frames: {frame_count}")
        print(f"FPS trung bình: {avg_fps:.1f}")
        
        if avg_fps >= 60:
            print("🏆 XUẤT SẮC!")
        elif avg_fps >= 30:
            print("✅ TỐT!")
        else:
            print("⚠️  Cân nhắc dùng model nhỏ hơn (yolov8n)")
    
    print(f"{'='*70}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Demo nhanh nhận diện vật thể",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ:
  # Detection trên video
  python quick_detection_demo.py --video data/videos/sample.mp4
  
  # Webcam
  python quick_detection_demo.py --webcam
  
  # Dùng model khác
  python quick_detection_demo.py --video sample.mp4 --model yolov8x.pt
  
  # CPU mode
  python quick_detection_demo.py --video sample.mp4 --device cpu
        """
    )
    
    # Mode
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--video", help="Video file path")
    mode.add_argument("--webcam", action="store_true", help="Dùng webcam")
    
    # Config
    parser.add_argument("--model", default="yolov8m.pt", 
                       help="YOLO model (yolov8n/s/m/l/x)")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--conf", type=float, default=0.5, 
                       help="Confidence threshold (0.0-1.0)")
    parser.add_argument("--camera", type=int, default=0, help="Camera ID")
    parser.add_argument("--duration", type=int, default=30, 
                       help="Webcam duration (seconds)")
    
    args = parser.parse_args()
    
    # Header
    print_header()
    
    # Check CUDA
    cuda_available = check_cuda()
    
    if args.device == "cuda" and not cuda_available:
        print("\n⚠️  Chuyển sang CPU mode (GPU không khả dụng)")
        args.device = "cpu"
    
    # Run
    if args.video:
        run_video_detection(args.video, args.model, args.device, args.conf)
    else:
        # Webcam mode - khuyến nghị dùng model nhỏ
        if 'yolov8m' in args.model or 'yolov8l' in args.model or 'yolov8x' in args.model:
            print(f"\n⚠️  Warning: {args.model} có thể chậm cho webcam")
            print("   Khuyến nghị: yolov8n hoặc yolov8s\n")
        
        run_webcam_detection(args.camera, args.model, args.device, args.conf, args.duration)


if __name__ == "__main__":
    main()

