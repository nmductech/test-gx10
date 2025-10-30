#!/usr/bin/env python3
"""
Video Tracking Test for ASUS GX10
Tests multi-object tracking performance
"""

import cv2
import torch
import time
import argparse
import sys
import os
from pathlib import Path
import json
from collections import defaultdict

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.metrics import MetricsCollector


class VideoTrackingTest:
    """Multi-object tracking test"""
    
    def __init__(self, model_name="yolov8m", device="cuda"):
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"
        self.model = None
        self.metrics = MetricsCollector("Video Tracking")
        
        print(f"Video Tracking Test")
        print(f"  Model: {model_name}")
        print(f"  Device: {self.device}")
    
    def load_model(self):
        """Load tracking model"""
        print("\nLoading model...")
        try:
            from ultralytics import YOLO
            self.model = YOLO(self.model_name)
            
            if self.device == "cuda":
                self.model.to(self.device)
            
            print("✓ Model loaded successfully")
        except ImportError:
            print("Error: ultralytics not installed")
            sys.exit(1)
    
    def track_video(self, video_path, save_output=False):
        """
        Run tracking on video
        
        Args:
            video_path: Path to video
            save_output: Save annotated video
        """
        if not os.path.exists(video_path):
            print(f"Error: Video not found: {video_path}")
            return
        
        print(f"\nProcessing: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print("Error: Could not open video")
            return
        
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video: {width}x{height} @ {fps}FPS, {total_frames} frames")
        
        # Output
        out = None
        if save_output:
            output_path = "results/02_video_analytics/tracking_output.mp4"
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            print(f"Output: {output_path}")
        
        self.metrics.start()
        frame_count = 0
        
        # Tracking statistics
        tracking_stats = {
            "total_tracks": set(),  # Unique track IDs
            "active_tracks_per_frame": [],
            "track_lifetimes": defaultdict(int),  # How long each track exists
            "id_switches": 0,  # Number of ID switches (approximation)
        }
        
        previous_ids = set()
        
        print("\nTracking objects...\n")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Track with YOLO
                frame_start = time.time()
                
                # Use track() method for tracking
                results = self.model.track(frame, persist=True, verbose=False)
                
                frame_time = time.time() - frame_start
                self.metrics.record_frame(frame_time)
                
                # Process tracking results
                result = results[0]
                
                current_ids = set()
                if result.boxes is not None and result.boxes.id is not None:
                    track_ids = result.boxes.id.cpu().numpy().astype(int)
                    
                    for track_id in track_ids:
                        current_ids.add(track_id)
                        tracking_stats["total_tracks"].add(track_id)
                        tracking_stats["track_lifetimes"][track_id] += 1
                    
                    # Detect ID switches (simple heuristic)
                    # IDs that disappeared and new IDs appeared
                    disappeared = previous_ids - current_ids
                    appeared = current_ids - previous_ids
                    if disappeared and appeared:
                        tracking_stats["id_switches"] += min(len(disappeared), len(appeared))
                
                tracking_stats["active_tracks_per_frame"].append(len(current_ids))
                previous_ids = current_ids
                
                # Annotate
                annotated_frame = result.plot()
                
                # Stats overlay
                current_fps = 1.0 / frame_time if frame_time > 0 else 0
                cv2.putText(annotated_frame, f"FPS: {current_fps:.1f}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Active Tracks: {len(current_ids)}", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Total Tracks: {len(tracking_stats['total_tracks'])}", (10, 110),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                cv2.imshow('Video Tracking', annotated_frame)
                
                if out is not None:
                    out.write(annotated_frame)
                
                frame_count += 1
                
                if frame_count % 30 == 0:
                    progress = (frame_count / total_frames) * 100
                    print(f"Progress: {progress:.1f}% | Active: {len(current_ids)} | Total: {len(tracking_stats['total_tracks'])}")
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\nStopped by user")
                    break
        
        finally:
            cap.release()
            if out is not None:
                out.release()
            cv2.destroyAllWindows()
        
        # Calculate statistics
        import statistics
        
        tracking_stats["unique_tracks"] = len(tracking_stats["total_tracks"])
        tracking_stats["total_tracks"] = tracking_stats["unique_tracks"]  # Convert set to int
        
        if tracking_stats["active_tracks_per_frame"]:
            tracking_stats["avg_active_tracks"] = statistics.mean(tracking_stats["active_tracks_per_frame"])
            tracking_stats["max_active_tracks"] = max(tracking_stats["active_tracks_per_frame"])
        else:
            tracking_stats["avg_active_tracks"] = 0
            tracking_stats["max_active_tracks"] = 0
        
        # Track lifetime stats
        if tracking_stats["track_lifetimes"]:
            lifetimes = list(tracking_stats["track_lifetimes"].values())
            tracking_stats["avg_track_lifetime"] = statistics.mean(lifetimes)
            tracking_stats["max_track_lifetime"] = max(lifetimes)
        else:
            tracking_stats["avg_track_lifetime"] = 0
            tracking_stats["max_track_lifetime"] = 0
        
        # Convert defaultdict to regular dict for JSON serialization
        tracking_stats["track_lifetimes"] = dict(tracking_stats["track_lifetimes"])
        
        # Clean up for JSON
        tracking_stats.pop("active_tracks_per_frame", None)
        
        self.print_results(frame_count, tracking_stats)
        
        return {
            "metrics": self.metrics.get_summary(),
            "tracking_stats": tracking_stats
        }
    
    def print_results(self, frame_count, stats):
        """Print tracking results"""
        print(f"\n{'='*60}")
        print("TRACKING RESULTS")
        print(f"{'='*60}")
        
        print(f"\nFrames Processed: {frame_count}")
        print(f"Total Unique Tracks: {stats['unique_tracks']}")
        print(f"Avg Active Tracks: {stats['avg_active_tracks']:.2f}")
        print(f"Max Active Tracks: {stats['max_active_tracks']}")
        print(f"Avg Track Lifetime: {stats['avg_track_lifetime']:.1f} frames")
        print(f"Max Track Lifetime: {stats['max_track_lifetime']} frames")
        print(f"ID Switches: {stats['id_switches']}")
        
        # Tracking quality
        if frame_count > 0:
            retention_rate = (stats['avg_track_lifetime'] / frame_count) * 100
            print(f"Track Retention Rate: {retention_rate:.1f}%")
        
        print(f"\n{'='*60}")
        
        self.metrics.print_summary()
        self.evaluate_performance(stats, frame_count)
    
    def evaluate_performance(self, stats, frame_count):
        """Evaluate tracking performance"""
        summary = self.metrics.get_summary()
        
        print(f"\n{'='*60}")
        print("PERFORMANCE EVALUATION")
        print(f"{'='*60}")
        
        # FPS
        if 'fps' in summary:
            avg_fps = summary['fps']['avg']
            print(f"\nTracking Speed:")
            print(f"  FPS: {avg_fps:.1f}")
            
            if avg_fps >= 30:
                print(f"  Rating: ✓ EXCELLENT")
            elif avg_fps >= 20:
                print(f"  Rating: ✓ GOOD")
            else:
                print(f"  Rating: ⚠ FAIR")
        
        # Tracking stability
        print(f"\nTracking Stability:")
        id_switch_rate = stats['id_switches'] / frame_count if frame_count > 0 else 0
        print(f"  ID Switch Rate: {id_switch_rate:.4f} switches/frame")
        
        if id_switch_rate < 0.01:
            print(f"  Rating: ✓ EXCELLENT (very stable)")
        elif id_switch_rate < 0.05:
            print(f"  Rating: ✓ GOOD")
        else:
            print(f"  Rating: ⚠ NEEDS IMPROVEMENT (many ID switches)")
        
        # Track persistence
        if frame_count > 0:
            retention = (stats['avg_track_lifetime'] / frame_count) * 100
            print(f"\nTrack Persistence:")
            print(f"  Retention: {retention:.1f}%")
            
            if retention > 50:
                print(f"  Rating: ✓ GOOD (tracks persist)")
            else:
                print(f"  Rating: ⚠ FAIR (short-lived tracks)")
        
        print(f"{'='*60}\n")
    
    def save_results(self, results, output_dir="results/02_video_analytics"):
        """Save results"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/tracking_{timestamp}.json"
        
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"✓ Results saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Video Tracking Test")
    parser.add_argument("--video", required=True, help="Path to video")
    parser.add_argument("--model", default="yolov8m.pt", help="Model")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--save-output", action="store_true", help="Save video")
    parser.add_argument("--save-results", action="store_true", help="Save JSON")
    
    args = parser.parse_args()
    
    test = VideoTrackingTest(model_name=args.model, device=args.device)
    test.load_model()
    results = test.track_video(args.video, save_output=args.save_output)
    
    if args.save_results:
        test.save_results(results)


if __name__ == "__main__":
    main()

