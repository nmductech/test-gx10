#!/usr/bin/env python3
"""
Real-Time Object Detection Demo với Camera
Nhận diện vật thể real-time sử dụng YOLOv8
"""

import cv2
import time
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))


def main():
    print("="*70)
    print("REAL-TIME OBJECT DETECTION DEMO")
    print("="*70)
    print("\nĐang khởi động camera và load model...")
    
    # Load YOLOv8 model
    try:
        from ultralytics import YOLO
        
        print("Loading YOLOv8 nano model...")
        model = YOLO('yolov8n.pt')  # Nano model - nhanh nhất
        print("✓ Model loaded successfully!")
        
    except Exception as e:
        print(f"Error loading model: {e}")
        return
    
    # Thử các camera IDs
    camera_id = 0
    cap = None
    
    for cam_id in range(5):  # Thử camera 0-4
        print(f"\nTrying camera {cam_id}...")
        cap = cv2.VideoCapture(cam_id)
        if cap.isOpened():
            camera_id = cam_id
            print(f"✓ Camera {cam_id} opened successfully!")
            break
        cap.release()
    
    if not cap or not cap.isOpened():
        print("\n✗ Could not open any camera!")
        print("\nTroubleshooting:")
        print("  1. Check camera permissions (System Preferences → Security)")
        print("  2. Close other apps using camera")
        print("  3. Try connecting external webcam")
        return
    
    # Get camera info
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    print(f"\nCamera Info:")
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps}")
    
    print("\n" + "="*70)
    print("STARTING REAL-TIME DETECTION")
    print("="*70)
    print("\nInstructions:")
    print("  • Move objects in front of camera")
    print("  • Press 'q' to quit")
    print("  • Press 's' to save screenshot")
    print("  • FPS and object count shown on screen")
    print("\n" + "="*70 + "\n")
    
    # Stats
    frame_count = 0
    start_time = time.time()
    fps_history = []
    detection_count = 0
    
    try:
        while True:
            frame_start = time.time()
            
            # Read frame
            ret, frame = cap.read()
            if not ret:
                print("Failed to read frame")
                break
            
            # Run detection
            results = model(frame, verbose=False)
            
            # Get detection info
            result = results[0]
            boxes = result.boxes
            
            num_objects = 0
            if boxes is not None:
                num_objects = len(boxes)
                detection_count += num_objects
            
            # Draw results
            annotated_frame = result.plot()
            
            # Calculate FPS
            frame_time = time.time() - frame_start
            current_fps = 1.0 / frame_time if frame_time > 0 else 0
            fps_history.append(current_fps)
            
            # Keep only last 30 frames for averaging
            if len(fps_history) > 30:
                fps_history.pop(0)
            
            avg_fps = sum(fps_history) / len(fps_history)
            
            # Add stats overlay
            # Background for text
            cv2.rectangle(annotated_frame, (5, 5), (350, 140), (0, 0, 0), -1)
            
            # FPS
            fps_color = (0, 255, 0) if current_fps >= 30 else (0, 165, 255) if current_fps >= 20 else (0, 0, 255)
            cv2.putText(annotated_frame, f"FPS: {current_fps:.1f} (Avg: {avg_fps:.1f})", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, fps_color, 2)
            
            # Objects detected
            cv2.putText(annotated_frame, f"Objects: {num_objects}", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Frame count
            cv2.putText(annotated_frame, f"Frames: {frame_count}", 
                       (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Latency
            latency_ms = frame_time * 1000
            cv2.putText(annotated_frame, f"Latency: {latency_ms:.1f}ms", 
                       (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Performance rating
            if current_fps >= 60:
                rating = "EXCELLENT"
                rating_color = (0, 255, 0)
            elif current_fps >= 30:
                rating = "GOOD"
                rating_color = (0, 255, 255)
            elif current_fps >= 20:
                rating = "FAIR"
                rating_color = (0, 165, 255)
            else:
                rating = "POOR"
                rating_color = (0, 0, 255)
            
            cv2.rectangle(annotated_frame, (width - 180, 5), (width - 5, 40), (0, 0, 0), -1)
            cv2.putText(annotated_frame, rating, (width - 170, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, rating_color, 2)
            
            # Show frame
            cv2.imshow('ASUS GX10 - Real-Time Object Detection', annotated_frame)
            
            frame_count += 1
            
            # Print progress every 30 frames
            if frame_count % 30 == 0:
                elapsed = time.time() - start_time
                print(f"Frame {frame_count} | FPS: {avg_fps:.1f} | Objects detected: {num_objects} | Elapsed: {elapsed:.1f}s")
            
            # Handle key press
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("\nQuitting...")
                break
            elif key == ord('s'):
                # Save screenshot
                screenshot_path = f"results/screenshot_{int(time.time())}.jpg"
                cv2.imwrite(screenshot_path, annotated_frame)
                print(f"✓ Screenshot saved: {screenshot_path}")
    
    except KeyboardInterrupt:
        print("\n\nStopped by user (Ctrl+C)")
    
    finally:
        # Cleanup
        total_time = time.time() - start_time
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Final stats
        print("\n" + "="*70)
        print("DETECTION COMPLETE")
        print("="*70)
        print(f"\nStatistics:")
        print(f"  Total frames: {frame_count}")
        print(f"  Duration: {total_time:.2f}s")
        print(f"  Average FPS: {frame_count/total_time:.1f}")
        
        if fps_history:
            import statistics
            print(f"  Avg FPS (computed): {statistics.mean(fps_history):.1f}")
            print(f"  Min FPS: {min(fps_history):.1f}")
            print(f"  Max FPS: {max(fps_history):.1f}")
        
        print(f"  Total detections: {detection_count}")
        print(f"  Avg detections/frame: {detection_count/frame_count:.2f}")
        
        print("\n" + "="*70)
        print("PERFORMANCE EVALUATION")
        print("="*70)
        
        avg_fps_final = statistics.mean(fps_history) if fps_history else 0
        
        if avg_fps_final >= 60:
            print("\n✓✓ EXCELLENT Performance!")
            print("   Real-time capable at 60+ FPS")
        elif avg_fps_final >= 30:
            print("\n✓ GOOD Performance!")
            print("   Real-time capable at 30+ FPS")
        elif avg_fps_final >= 20:
            print("\n⚠ FAIR Performance")
            print("   Acceptable for some use cases")
        else:
            print("\n✗ NEEDS IMPROVEMENT")
            print("   Below real-time threshold")
        
        print(f"\nNote: Đây là CPU performance (Mac ARM64)")
        print(f"      Trên GX10 với GPU: Expect 3-10x faster!")
        print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()


