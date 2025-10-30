#!/usr/bin/env python3
"""
Download Test Videos cho Object Detection
Tải các video phức tạp, chất lượng cao để test models
"""

import os
import sys
import urllib.request
import json
from pathlib import Path
import hashlib


class VideoDownloader:
    """Download test videos từ nhiều nguồn"""
    
    def __init__(self, output_dir="data/videos"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Danh sách video test (public domain, miễn phí)
        self.videos = {
            "crowded_street": {
                "name": "Crowded Street Scene",
                "url": "https://www.pexels.com/download/video/2670/",
                "description": "Đường phố đông đúc - Test nhiều người",
                "difficulty": "Hard",
                "size": "~50MB",
                "features": ["Nhiều người", "Di chuyển nhanh", "Occlusion"],
            },
            "traffic": {
                "name": "Heavy Traffic",
                "url": "https://www.pexels.com/download/video/2103/",
                "description": "Giao thông đông - Test nhiều xe",
                "difficulty": "Medium",
                "size": "~30MB",
                "features": ["Nhiều xe", "Tốc độ cao", "Overlap"],
            },
            "people_walking": {
                "name": "People Walking",
                "url": "https://www.pexels.com/download/video/855564/",
                "description": "Người đi bộ - Test tracking",
                "difficulty": "Medium",
                "size": "~40MB",
                "features": ["Multiple tracks", "Occlusion", "Scale variation"],
            },
        }
        
        # Alternative: Direct download links (backup)
        self.direct_links = [
            {
                "name": "pedestrian_tracking",
                "url": "https://motchallenge.net/data/MOT17/train/MOT17-02-FRCNN.zip",
                "description": "MOT17 Dataset - Tracking người đi bộ",
                "difficulty": "Very Hard",
                "size": "~200MB",
                "type": "dataset",
            },
        ]
    
    def print_header(self):
        """In header"""
        print("\n" + "="*70)
        print("  TẢI VIDEO TEST CHO OBJECT DETECTION")
        print("="*70 + "\n")
    
    def download_with_progress(self, url, output_path):
        """Download file với progress bar"""
        
        def show_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                percent = min(100, (downloaded / total_size) * 100)
                mb_downloaded = downloaded / 1024 / 1024
                mb_total = total_size / 1024 / 1024
                
                bar_length = 40
                filled = int(bar_length * percent / 100)
                bar = '█' * filled + '░' * (bar_length - filled)
                
                print(f'\r  [{bar}] {percent:.1f}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)', 
                      end='', flush=True)
        
        try:
            print(f"\n  Đang tải: {output_path.name}")
            urllib.request.urlretrieve(url, output_path, show_progress)
            print()  # New line after progress
            return True
        except Exception as e:
            print(f"\n  ✗ Lỗi: {e}")
            return False
    
    def download_from_youtube_dl(self, video_id, output_name):
        """Download từ YouTube (nếu có yt-dlp)"""
        try:
            import subprocess
            
            output_path = self.output_dir / f"{output_name}.mp4"
            
            cmd = [
                "yt-dlp",
                "-f", "best[height<=1080]",
                "-o", str(output_path),
                f"https://www.youtube.com/watch?v={video_id}"
            ]
            
            print(f"  Đang tải từ YouTube: {video_id}")
            subprocess.run(cmd, check=True)
            return True
            
        except FileNotFoundError:
            print("  ⚠️  yt-dlp chưa cài đặt")
            print("     Cài: pip install yt-dlp")
            return False
        except Exception as e:
            print(f"  ✗ Lỗi: {e}")
            return False
    
    def get_sample_videos(self):
        """Các video test mẫu từ nguồn công khai"""
        
        # Video test chất lượng cao từ các nguồn mở
        samples = [
            {
                "name": "pedestrians_day.mp4",
                "url": "https://github.com/intel-iot-devkit/sample-videos/raw/master/people-detection.mp4",
                "description": "Người đi bộ ban ngày - Easy",
                "size": "~5MB",
                "difficulty": "Easy",
                "features": ["Ánh sáng tốt", "Ít overlap"],
            },
            {
                "name": "car_detection.mp4",
                "url": "https://github.com/intel-iot-devkit/sample-videos/raw/master/car-detection.mp4",
                "description": "Phát hiện xe - Medium",
                "size": "~3MB",
                "difficulty": "Medium",
                "features": ["Nhiều xe", "Góc khác nhau"],
            },
            {
                "name": "face_demographics.mp4",
                "url": "https://github.com/intel-iot-devkit/sample-videos/raw/master/face-demographics-walking.mp4",
                "description": "Người đi bộ - Face + Body",
                "size": "~4MB",
                "difficulty": "Medium",
                "features": ["Multiple people", "Walking"],
            },
        ]
        
        return samples
    
    def download_sample_videos(self):
        """Download các video mẫu"""
        samples = self.get_sample_videos()
        
        print("📥 DOWNLOAD VIDEO MẪU")
        print("="*70)
        
        successful = 0
        failed = 0
        
        for i, video in enumerate(samples, 1):
            print(f"\n[{i}/{len(samples)}] {video['name']}")
            print(f"  Mô tả: {video['description']}")
            print(f"  Độ khó: {video['difficulty']}")
            print(f"  Size: {video['size']}")
            print(f"  Features: {', '.join(video['features'])}")
            
            output_path = self.output_dir / video['name']
            
            if output_path.exists():
                print(f"  ✓ Đã tồn tại: {output_path}")
                successful += 1
                continue
            
            if self.download_with_progress(video['url'], output_path):
                print(f"  ✓ Tải thành công!")
                successful += 1
            else:
                print(f"  ✗ Tải thất bại")
                failed += 1
        
        return successful, failed
    
    def download_youtube_videos(self):
        """Download video từ YouTube (Creative Commons)"""
        
        # Video Creative Commons/Public Domain từ YouTube
        yt_videos = [
            {
                "id": "MNn9qKG2UFI",  # Example - thay bằng video thực
                "name": "traffic_4k",
                "description": "Giao thông 4K - Very Hard",
                "difficulty": "Very Hard",
            },
        ]
        
        print("\n📥 DOWNLOAD TỪ YOUTUBE (Cần yt-dlp)")
        print("="*70)
        
        # Check if yt-dlp available
        try:
            import subprocess
            subprocess.run(["yt-dlp", "--version"], 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL)
            yt_dlp_available = True
        except:
            yt_dlp_available = False
        
        if not yt_dlp_available:
            print("\n⚠️  yt-dlp chưa cài đặt")
            print("   Để tải video từ YouTube:")
            print("   pip install yt-dlp")
            return 0, 0
        
        successful = 0
        for video in yt_videos:
            if self.download_from_youtube_dl(video['id'], video['name']):
                successful += 1
        
        return successful, 0
    
    def create_custom_test_video(self):
        """Tạo video test tổng hợp từ webcam (optional)"""
        print("\n🎥 TẠO VIDEO TEST TỪ WEBCAM")
        print("="*70)
        print("Bạn có thể tạo video test riêng:")
        print("  python tests/01_realtime_processing/webcam_inference.py \\")
        print("    --duration 60 --model yolov8m.pt --save-video")
        print()
    
    def list_available_videos(self):
        """Liệt kê video hiện có"""
        print("\n📁 VIDEO HIỆN CÓ")
        print("="*70)
        
        videos = list(self.output_dir.glob("*.mp4")) + \
                list(self.output_dir.glob("*.avi"))
        
        if not videos:
            print("  Chưa có video nào")
            return
        
        total_size = 0
        for video in videos:
            size_mb = video.stat().st_size / 1024 / 1024
            total_size += size_mb
            print(f"  • {video.name:30s} ({size_mb:.1f} MB)")
        
        print(f"\nTổng: {len(videos)} videos, {total_size:.1f} MB")
    
    def show_menu(self):
        """Menu tương tác"""
        while True:
            print("\n" + "="*70)
            print("MENU - DOWNLOAD VIDEO TEST")
            print("="*70)
            print("\n1) Download video mẫu (Intel IoT - Dễ)")
            print("2) Tải từ YouTube (Cần yt-dlp)")
            print("3) Xem video hiện có")
            print("4) Hướng dẫn tạo video riêng")
            print("5) Tải tất cả")
            print("0) Thoát")
            
            choice = input("\nLựa chọn [0-5]: ").strip()
            
            if choice == "1":
                self.download_sample_videos()
            elif choice == "2":
                self.download_youtube_videos()
            elif choice == "3":
                self.list_available_videos()
            elif choice == "4":
                self.create_custom_test_video()
            elif choice == "5":
                print("\n📥 TẢI TẤT CẢ")
                print("="*70)
                s1, f1 = self.download_sample_videos()
                s2, f2 = self.download_youtube_videos()
                print(f"\n✓ Tổng: {s1+s2} thành công, {f1+f2} thất bại")
            elif choice == "0":
                print("\nTạm biệt!")
                break
            else:
                print("❌ Lựa chọn không hợp lệ")
    
    def download_mot_dataset(self):
        """Download MOT (Multiple Object Tracking) dataset"""
        print("\n📥 DOWNLOAD MOT DATASET (Chuyên nghiệp)")
        print("="*70)
        print("\nMOT Challenge Dataset - Video tracking chất lượng cao")
        print("⚠️  Warning: Rất lớn (1-10GB)")
        print("\nDownload thủ công từ:")
        print("  https://motchallenge.net/")
        print("\nHoặc dùng script:")
        print("  wget https://motchallenge.net/data/MOT17/train/MOT17-02-FRCNN.zip")
        print()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Download video test cho object detection",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ:
  # Download tất cả video mẫu
  python download_test_videos.py --all
  
  # Chỉ download mẫu dễ
  python download_test_videos.py --samples
  
  # Menu tương tác
  python download_test_videos.py --interactive
  
  # Xem video hiện có
  python download_test_videos.py --list
        """
    )
    
    parser.add_argument("--all", action="store_true", 
                       help="Download tất cả video")
    parser.add_argument("--samples", action="store_true",
                       help="Download video mẫu")
    parser.add_argument("--youtube", action="store_true",
                       help="Download từ YouTube")
    parser.add_argument("--list", action="store_true",
                       help="Liệt kê video hiện có")
    parser.add_argument("--interactive", "-i", action="store_true",
                       help="Chế độ tương tác")
    parser.add_argument("--output", "-o", default="data/videos",
                       help="Thư mục output")
    
    args = parser.parse_args()
    
    downloader = VideoDownloader(args.output)
    downloader.print_header()
    
    if args.list:
        downloader.list_available_videos()
    elif args.samples:
        downloader.download_sample_videos()
    elif args.youtube:
        downloader.download_youtube_videos()
    elif args.all:
        print("📥 DOWNLOAD TẤT CẢ VIDEO")
        print("="*70)
        s1, f1 = downloader.download_sample_videos()
        s2, f2 = downloader.download_youtube_videos()
        print(f"\n{'='*70}")
        print(f"KẾT QUẢ: {s1+s2} thành công, {f1+f2} thất bại")
        print(f"{'='*70}")
        downloader.list_available_videos()
    elif args.interactive or len(sys.argv) == 1:
        downloader.show_menu()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

