#!/usr/bin/env python3
"""
Video Object Detection Demo
Nhận diện vật thể trong video (không cần camera permission)
"""

import cv2
import time
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))


def main():
    print("="*70)
    print("VIDEO OBJECT DETECTION DEMO")
    print("="*70)
    
    video_path = "data/videos/sample.mp4"
    
    print(f"\nLoading video: {video_path}")
    
    # Check video exists
    if not Path(video_path).exists():
        print(f"✗ Video not found: {video_path}")
        return
    
    # Load YOLOv8
    print("Loading YOLOv8 model...")
    try:
        from ultralytics import YOLO
        model = YOLO('yolov8n.pt')
        print("✓ Model loaded!")
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("✗ Could not open video")
        return
    
    # Video info
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"\nVideo Info:")
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps}")
    print(f"  Frames: {total_frames}")
    print(f"  Duration: {total_frames/fps:.1f}s")
    
    print("\n" + "="*70)
    print("PROCESSING VIDEO")
    print("="*70 + "\n")
    
    frame_count = 0
    start_time = time.time()
    fps_history = []
    detections_summary = {}
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_start = time.time()
        
        # Detect
        results = model(frame, verbose=False)
        result = results[0]
        boxes = result.boxes
        
        frame_time = time.time() - frame_start
        current_fps = 1.0 / frame_time if frame_time > 0 else 0
        fps_history.append(current_fps)
        
        # Count detections by class
        if boxes is not None and len(boxes) > 0:
            for box in boxes:
                cls_id = int(box.cls[0])
                cls_name = result.names[cls_id]
                conf = float(box.conf[0])
                
                if cls_name not in detections_summary:
                    detections_summary[cls_name] = {
                        'count': 0,
                        'avg_conf': []
                    }
                
                detections_summary[cls_name]['count'] += 1
                detections_summary[cls_name]['avg_conf'].append(conf)
        
        frame_count += 1
        
        # Progress
        if frame_count % 30 == 0 or frame_count == total_frames:
            progress = (frame_count / total_frames) * 100
            print(f"Progress: {progress:5.1f}% | Frame {frame_count}/{total_frames} | FPS: {current_fps:.1f}")
    
    cap.release()
    
    # Calculate stats
    total_time = time.time() - start_time
    
    print("\n" + "="*70)
    print("RESULTS")
    print("="*70)
    
    print(f"\nProcessing Stats:")
    print(f"  Frames processed: {frame_count}")
    print(f"  Processing time: {total_time:.2f}s")
    print(f"  Processing FPS: {frame_count/total_time:.1f}")
    print(f"  Video FPS: {fps}")
    print(f"  Real-time capable: {'YES ✓' if frame_count/total_time >= fps else 'NO ✗'}")
    
    if fps_history:
        import statistics
        avg_fps = statistics.mean(fps_history)
        min_fps = min(fps_history)
        max_fps = max(fps_history)
        
        print(f"\nFPS Analysis:")
        print(f"  Average: {avg_fps:.1f}")
        print(f"  Min: {min_fps:.1f}")
        print(f"  Max: {max_fps:.1f}")
        print(f"  Std Dev: {statistics.stdev(fps_history):.2f}")
    
    # Detections
    print(f"\nObjects Detected:")
    if detections_summary:
        total_detections = sum(d['count'] for d in detections_summary.values())
        print(f"  Total detections: {total_detections}")
        print(f"  Avg per frame: {total_detections/frame_count:.2f}")
        print(f"\n  By class:")
        
        sorted_classes = sorted(detections_summary.items(), 
                               key=lambda x: x[1]['count'], 
                               reverse=True)
        
        for cls_name, data in sorted_classes:
            avg_conf = statistics.mean(data['avg_conf'])
            percentage = (data['count'] / total_detections) * 100
            print(f"    {cls_name:15s}: {data['count']:4d} ({percentage:5.1f}%) | Avg conf: {avg_conf:.3f}")
    else:
        print("  No objects detected")
    
    # Performance evaluation
    print("\n" + "="*70)
    print("PERFORMANCE EVALUATION")
    print("="*70)
    
    avg_fps = statistics.mean(fps_history) if fps_history else 0
    
    print(f"\nProcessing Speed: {avg_fps:.1f} FPS")
    
    if avg_fps >= 60:
        rating = "EXCELLENT ✓✓"
        note = "Can process 60fps video real-time"
    elif avg_fps >= 30:
        rating = "GOOD ✓"
        note = "Can process 30fps video real-time"
    elif avg_fps >= 20:
        rating = "FAIR ⚠"
        note = "Acceptable for offline processing"
    else:
        rating = "POOR ✗"
        note = "Slow processing"
    
    print(f"Rating: {rating}")
    print(f"Note: {note}")
    
    # Comparison
    speedup = avg_fps / fps
    print(f"\nSpeedup vs video FPS: {speedup:.2f}x")
    
    if speedup >= 2:
        print("✓ Can process 2x faster than real-time!")
    elif speedup >= 1:
        print("✓ Real-time processing capable")
    else:
        print("⚠ Slower than real-time")
    
    print(f"\nNote: This is CPU performance (Mac ARM64)")
    print(f"      On GX10 with GPU: Expect 3-10x faster!")
    
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()


