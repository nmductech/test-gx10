#!/bin/bash

# Download Test Videos cho Object Detection
# Script đơn giản dùng wget/curl

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Output directory
OUTPUT_DIR="data/videos"
mkdir -p "$OUTPUT_DIR"

echo -e "${BLUE}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                                                                  ║${NC}"
echo -e "${BLUE}║           TẢI VIDEO TEST - OBJECT DETECTION                     ║${NC}"
echo -e "${BLUE}║                                                                  ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check for wget or curl
if command -v wget &> /dev/null; then
    DOWNLOADER="wget"
    DOWNLOAD_CMD="wget -c -O"
elif command -v curl &> /dev/null; then
    DOWNLOADER="curl"
    DOWNLOAD_CMD="curl -L -o"
else
    echo -e "${RED}✗ Không tìm thấy wget hoặc curl${NC}"
    echo "  Cài đặt:"
    echo "    macOS: brew install wget"
    echo "    Ubuntu: sudo apt install wget"
    exit 1
fi

echo -e "${GREEN}✓ Sử dụng: $DOWNLOADER${NC}"
echo ""

# Video sources (Public domain / Creative Commons)
declare -A VIDEOS

# Intel IoT Sample Videos (Miễn phí, nhẹ)
VIDEOS["pedestrians"]="https://github.com/intel-iot-devkit/sample-videos/raw/master/people-detection.mp4"
VIDEOS["cars"]="https://github.com/intel-iot-devkit/sample-videos/raw/master/car-detection.mp4"
VIDEOS["face_walking"]="https://github.com/intel-iot-devkit/sample-videos/raw/master/face-demographics-walking.mp4"
VIDEOS["face_standing"]="https://github.com/intel-iot-devkit/sample-videos/raw/master/face-demographics-walking-and-pause.mp4"

# OpenCV Sample Videos
VIDEOS["vtest"]="https://github.com/opencv/opencv/raw/master/samples/data/vtest.avi"

# Sample videos từ các nguồn khác (backup URLs)
VIDEOS["people_crossing"]="https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4"

# Function to download
download_video() {
    local name=$1
    local url=$2
    local output="${OUTPUT_DIR}/${name}.mp4"
    
    echo -e "\n${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}📥 Đang tải: ${name}${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo "   URL: $url"
    echo "   Output: $output"
    
    if [[ -f "$output" ]]; then
        local size=$(du -h "$output" | cut -f1)
        echo -e "${GREEN}   ✓ Đã tồn tại ($size)${NC}"
        return 0
    fi
    
    echo ""
    if $DOWNLOAD_CMD "$output" "$url"; then
        local size=$(du -h "$output" | cut -f1)
        echo -e "\n${GREEN}   ✓ Tải thành công! ($size)${NC}"
        return 0
    else
        echo -e "\n${RED}   ✗ Tải thất bại${NC}"
        rm -f "$output"
        return 1
    fi
}

# Menu
show_menu() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo "  MENU - CHỌN VIDEO MUỐN TẢI"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
    echo "  1) Tải tất cả video mẫu (Intel IoT - ~15MB)"
    echo "  2) Chỉ tải video người đi bộ (pedestrians)"
    echo "  3) Chỉ tải video xe hơi (cars)"
    echo "  4) Chỉ tải video khuôn mặt (faces)"
    echo "  5) Tải video OpenCV sample"
    echo "  6) Xem video hiện có"
    echo "  7) Hướng dẫn tải video từ YouTube"
    echo "  8) Hướng dẫn dataset chuyên nghiệp"
    echo "  0) Thoát"
    echo ""
}

# List existing videos
list_videos() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo "  VIDEO HIỆN CÓ"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
    
    if [[ ! -d "$OUTPUT_DIR" ]] || [[ -z "$(ls -A $OUTPUT_DIR 2>/dev/null)" ]]; then
        echo "  Chưa có video nào"
        return
    fi
    
    total_size=0
    count=0
    
    for video in "$OUTPUT_DIR"/*.{mp4,avi} 2>/dev/null; do
        if [[ -f "$video" ]]; then
            size=$(du -h "$video" | cut -f1)
            name=$(basename "$video")
            printf "  %-40s %10s\n" "$name" "$size"
            ((count++))
        fi
    done
    
    if [[ $count -eq 0 ]]; then
        echo "  Chưa có video nào"
    else
        echo ""
        echo "  Tổng: $count videos"
    fi
}

# YouTube download guide
youtube_guide() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo "  HƯỚNG DẪN TẢI TỪ YOUTUBE"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
    echo "📌 Cài đặt yt-dlp:"
    echo ""
    echo "  pip install yt-dlp"
    echo ""
    echo "📌 Tải video từ YouTube:"
    echo ""
    echo "  # Tải video chất lượng cao (1080p)"
    echo "  yt-dlp -f 'best[height<=1080]' -o '$OUTPUT_DIR/video.mp4' 'URL_YOUTUBE'"
    echo ""
    echo "  # Tải video 720p (nhẹ hơn)"
    echo "  yt-dlp -f 'best[height<=720]' -o '$OUTPUT_DIR/video.mp4' 'URL_YOUTUBE'"
    echo ""
    echo "📌 Ví dụ - Video Creative Commons:"
    echo ""
    echo "  # Video giao thông"
    echo "  yt-dlp -f 'best[height<=1080]' \\"
    echo "    -o '$OUTPUT_DIR/traffic.mp4' \\"
    echo "    'https://www.youtube.com/watch?v=YOUR_VIDEO_ID'"
    echo ""
    echo "⚠️  Chỉ tải video có license Creative Commons hoặc Public Domain!"
    echo ""
}

# Professional dataset guide
dataset_guide() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo "  DATASET CHUYÊN NGHIỆP"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
    echo "🎯 MOT Challenge (Multiple Object Tracking)"
    echo "   https://motchallenge.net/"
    echo "   - Video tracking chất lượng cao"
    echo "   - Ground truth annotations"
    echo "   - Size: 1-10GB"
    echo ""
    echo "   Download:"
    echo "   wget https://motchallenge.net/data/MOT17/train/MOT17-02-FRCNN.zip"
    echo "   unzip MOT17-02-FRCNN.zip -d $OUTPUT_DIR/"
    echo ""
    echo "🎯 COCO Dataset (Common Objects in Context)"
    echo "   https://cocodataset.org/"
    echo "   - Images + Videos"
    echo "   - 80+ object classes"
    echo "   - Size: Very large (>100GB)"
    echo ""
    echo "🎯 Cityscapes (Autonomous Driving)"
    echo "   https://www.cityscapes-dataset.com/"
    echo "   - Urban scenes"
    echo "   - Semantic segmentation"
    echo "   - Cần đăng ký"
    echo ""
    echo "🎯 KITTI (Autonomous Driving)"
    echo "   http://www.cvlibs.net/datasets/kitti/"
    echo "   - 3D object detection"
    echo "   - Stereo camera"
    echo "   - Point cloud"
    echo ""
    echo "🎯 Pexels Videos (Miễn phí)"
    echo "   https://www.pexels.com/videos/"
    echo "   - Video chất lượng cao"
    echo "   - Miễn phí commercial use"
    echo "   - Tải thủ công hoặc dùng API"
    echo ""
}

# Download all
download_all() {
    echo ""
    echo -e "${GREEN}📥 TẢI TẤT CẢ VIDEO MẪU${NC}"
    
    success=0
    failed=0
    
    for name in "${!VIDEOS[@]}"; do
        if download_video "$name" "${VIDEOS[$name]}"; then
            ((success++))
        else
            ((failed++))
        fi
    done
    
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}✓ Thành công: $success${NC}"
    echo -e "${RED}✗ Thất bại: $failed${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
}

# Main menu loop
main_menu() {
    while true; do
        show_menu
        read -p "Lựa chọn [0-8]: " choice
        
        case $choice in
            1)
                download_all
                ;;
            2)
                download_video "pedestrians" "${VIDEOS[pedestrians]}"
                ;;
            3)
                download_video "cars" "${VIDEOS[cars]}"
                ;;
            4)
                download_video "face_walking" "${VIDEOS[face_walking]}"
                download_video "face_standing" "${VIDEOS[face_standing]}"
                ;;
            5)
                download_video "vtest" "${VIDEOS[vtest]}"
                ;;
            6)
                list_videos
                ;;
            7)
                youtube_guide
                ;;
            8)
                dataset_guide
                ;;
            0)
                echo ""
                echo "Tạm biệt!"
                exit 0
                ;;
            *)
                echo -e "${RED}❌ Lựa chọn không hợp lệ${NC}"
                ;;
        esac
        
        echo ""
        read -p "Nhấn Enter để tiếp tục..."
    done
}

# Parse arguments
if [[ $# -eq 0 ]]; then
    # No arguments - show menu
    main_menu
else
    case "$1" in
        --all|-a)
            download_all
            ;;
        --list|-l)
            list_videos
            ;;
        --youtube|-y)
            youtube_guide
            ;;
        --dataset|-d)
            dataset_guide
            ;;
        --help|-h)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --all, -a       Tải tất cả video"
            echo "  --list, -l      Liệt kê video hiện có"
            echo "  --youtube, -y   Hướng dẫn YouTube"
            echo "  --dataset, -d   Hướng dẫn dataset"
            echo "  --help, -h      Hiển thị help"
            echo ""
            echo "Không có arguments: Hiển thị menu tương tác"
            ;;
        *)
            echo -e "${RED}✗ Tham số không hợp lệ: $1${NC}"
            echo "Chạy '$0 --help' để xem hướng dẫn"
            exit 1
            ;;
    esac
fi

