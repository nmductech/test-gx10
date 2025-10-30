#!/bin/bash

# Script chạy các test nhận diện vật thể
# ASUS GX10 Testing Suite

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# Header
clear
echo -e "${BLUE}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                                                                  ║${NC}"
echo -e "${BLUE}║           NHẬN DIỆN VẬT THỂ - TEST SUITE                        ║${NC}"
echo -e "${BLUE}║                                                                  ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check virtual environment
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo -e "${YELLOW}⚠️  Virtual environment chưa được kích hoạt${NC}"
    echo -e "${YELLOW}   Đang kích hoạt...${NC}"
    source venv/bin/activate
    echo -e "${GREEN}✓ Đã kích hoạt venv${NC}"
    echo ""
fi

# Function: List available videos
list_videos() {
    local video_dir="data/videos"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}📹 VIDEO TEST HIỆN CÓ${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    
    local count=0
    local videos=()
    
    if [[ -d "$video_dir" ]]; then
        while IFS= read -r -d '' video; do
            ((count++))
            videos+=("$video")
            local size=$(du -h "$video" | cut -f1)
            local name=$(basename "$video")
            echo -e "  ${GREEN}$count)${NC} $name ${YELLOW}($size)${NC}"
        done < <(find "$video_dir" -maxdepth 1 -type f \( -name "*.mp4" -o -name "*.avi" -o -name "*.mov" \) -print0 | sort -z)
    fi
    
    if [[ $count -eq 0 ]]; then
        echo -e "  ${RED}✗ Chưa có video nào${NC}"
        echo ""
        echo -e "  ${YELLOW}Tải video mẫu:${NC}"
        echo -e "    ${CYAN}./download_videos.sh --all${NC}"
        echo ""
        return 1
    fi
    
    echo ""
    echo -e "  ${GREEN}0)${NC} Nhập đường dẫn khác"
    echo -e "  ${GREEN}d)${NC} Tải thêm video mẫu"
    echo ""
    
    return 0
}

# Function: Select video
select_video() {
    local video_dir="data/videos"
    
    while true; do
        if ! list_videos; then
            echo -e "${YELLOW}Bạn muốn tải video mẫu không? [y/n]:${NC} "
            read -p "" download_choice
            if [[ "$download_choice" == "y" ]] || [[ "$download_choice" == "Y" ]]; then
                echo ""
                echo -e "${CYAN}Đang tải video mẫu...${NC}"
                ./download_videos.sh --all || true
                echo ""
                continue
            else
                return 1
            fi
        fi
        
        read -p "Chọn video [0-9/d]: " video_choice
        
        if [[ "$video_choice" == "d" ]] || [[ "$video_choice" == "D" ]]; then
            echo ""
            echo -e "${CYAN}Đang tải video mẫu...${NC}"
            ./download_videos.sh --all || true
            echo ""
            continue
        elif [[ "$video_choice" == "0" ]]; then
            read -p "Nhập đường dẫn video: " custom_path
            if [[ -f "$custom_path" ]]; then
                SELECTED_VIDEO="$custom_path"
                return 0
            else
                echo -e "${RED}✗ File không tồn tại${NC}"
                echo ""
                continue
            fi
        elif [[ "$video_choice" =~ ^[0-9]+$ ]]; then
            local videos=()
            while IFS= read -r -d '' video; do
                videos+=("$video")
            done < <(find "$video_dir" -maxdepth 1 -type f \( -name "*.mp4" -o -name "*.avi" -o -name "*.mov" \) -print0 | sort -z)
            
            local idx=$((video_choice - 1))
            if [[ $idx -ge 0 ]] && [[ $idx -lt ${#videos[@]} ]]; then
                SELECTED_VIDEO="${videos[$idx]}"
                echo ""
                echo -e "${GREEN}✓ Đã chọn: $(basename "$SELECTED_VIDEO")${NC}"
                return 0
            else
                echo -e "${RED}✗ Lựa chọn không hợp lệ${NC}"
                echo ""
            fi
        else
            echo -e "${RED}✗ Lựa chọn không hợp lệ${NC}"
            echo ""
        fi
    done
}

# Step 1: Choose mode (Video or Realtime)
echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${MAGENTA}BƯỚC 1: CHỌN CHẾ ĐỘ TEST${NC}"
echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "  ${GREEN}1)${NC} 📹 Test với VIDEO (file mp4/avi/mov)"
echo -e "  ${GREEN}2)${NC} 🎥 Test REALTIME (webcam)"
echo ""
read -p "Chọn chế độ [1-2]: " mode_choice

if [[ "$mode_choice" == "1" ]]; then
    TEST_MODE="video"
    echo ""
    echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${MAGENTA}BƯỚC 2: CHỌN VIDEO${NC}"
    echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    
    if ! select_video; then
        echo -e "${RED}✗ Không có video để test${NC}"
        exit 1
    fi
    
    VIDEO_PATH="$SELECTED_VIDEO"
    
elif [[ "$mode_choice" == "2" ]]; then
    TEST_MODE="realtime"
    echo ""
    echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${MAGENTA}BƯỚC 2: CẤU HÌNH WEBCAM${NC}"
    echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    read -p "Camera ID [0]: " camera_id
    camera_id=${camera_id:-0}
    
    read -p "Duration (giây) [30]: " duration
    duration=${duration:-30}
    
    CAMERA_ID="$camera_id"
    DURATION="$duration"
    VIDEO_PATH=""
    
    echo ""
    echo -e "${GREEN}✓ Webcam ID: $CAMERA_ID${NC}"
    echo -e "${GREEN}✓ Duration: ${DURATION}s${NC}"
else
    echo -e "${RED}✗ Lựa chọn không hợp lệ${NC}"
    exit 1
fi

# Step 3: Choose test type
echo ""
echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${MAGENTA}BƯỚC 3: CHỌN LOẠI TEST${NC}"
echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

if [[ "$TEST_MODE" == "video" ]]; then
    echo -e "  ${GREEN}1)${NC} ⚡ Quick Demo - Chạy nhanh với YOLOv8m"
    echo -e "  ${GREEN}2)${NC} 📊 So sánh tất cả models (n/s/m/l/x)"
    echo -e "  ${GREEN}3)${NC} 🎯 Test model cụ thể"
    echo -e "  ${GREEN}4)${NC} 🔍 Test tracking (theo dõi vật thể)"
    echo -e "  ${GREEN}5)${NC} 🚀 Chạy tất cả tests chi tiết"
    echo ""
    read -p "Lựa chọn [1-5]: " choice
else
    echo -e "  ${GREEN}1)${NC} ⚡ Quick webcam demo với YOLOv8n"
    echo -e "  ${GREEN}2)${NC} 🎯 Chọn model cụ thể"
    echo -e "  ${GREEN}3)${NC} 📊 So sánh nhiều models"
    echo ""
    read -p "Lựa chọn [1-3]: " choice
fi

# Execute tests based on mode
if [[ "$TEST_MODE" == "video" ]]; then
    # VIDEO MODE
    case $choice in
        1)
            echo ""
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${BLUE}⚡ QUICK DEMO - VIDEO${NC}"
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            python quick_detection_demo.py \
                --video "$VIDEO_PATH" \
                --model yolov8m.pt \
                --device cuda \
                --conf 0.5
            ;;
        
        2)
            echo ""
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${BLUE}📊 SO SÁNH TẤT CẢ MODELS${NC}"
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            echo "Đang test: YOLOv8n, YOLOv8s, YOLOv8m, YOLOv8l, YOLOv8x"
            echo "Thời gian dự kiến: 5-10 phút"
            echo ""
            
            python compare_detection_models.py \
                --video "$VIDEO_PATH" \
                --models yolov8n.pt yolov8s.pt yolov8m.pt yolov8l.pt yolov8x.pt \
                --device cuda \
                --max-frames 300 \
                --save
            ;;
        
        3)
            echo ""
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${BLUE}🎯 TEST MODEL CỤ THỂ${NC}"
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            echo "Chọn model:"
            echo "  1) YOLOv8n (nhanh nhất - 95 FPS)"
            echo "  2) YOLOv8s (nhẹ - 73 FPS)"
            echo "  3) YOLOv8m (cân bằng - 51 FPS) ⭐"
            echo "  4) YOLOv8l (chính xác - 36 FPS)"
            echo "  5) YOLOv8x (chính xác nhất - 24 FPS)"
            echo ""
            read -p "Lựa chọn [1-5]: " model_choice
            
            case $model_choice in
                1) MODEL="yolov8n.pt" ;;
                2) MODEL="yolov8s.pt" ;;
                3) MODEL="yolov8m.pt" ;;
                4) MODEL="yolov8l.pt" ;;
                5) MODEL="yolov8x.pt" ;;
                *) echo "Lựa chọn không hợp lệ"; exit 1 ;;
            esac
            
            echo ""
            echo -e "${GREEN}✓ Testing với $MODEL${NC}"
            echo ""
            
            python tests/02_video_analytics/object_detection.py \
                --video "$VIDEO_PATH" \
                --model "$MODEL" \
                --device cuda \
                --conf 0.5 \
                --save-results \
                --save-output
            ;;
        
        4)
            echo ""
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${BLUE}🔍 VIDEO TRACKING${NC}"
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            
            python tests/02_video_analytics/video_tracking.py \
                --video "$VIDEO_PATH" \
                --model yolov8m.pt \
                --device cuda \
                --save-results \
                --save-output
            ;;
        
        5)
            echo ""
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${BLUE}🚀 CHẠY TẤT CẢ TESTS${NC}"
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            echo "Thời gian dự kiến: 10-15 phút"
            echo ""
            
            # 1. Quick demo
            echo -e "${YELLOW}[1/4] Quick Demo${NC}"
            python quick_detection_demo.py \
                --video "$VIDEO_PATH" \
                --model yolov8m.pt \
                --device cuda
            
            # 2. Object detection
            echo -e "\n${YELLOW}[2/4] Object Detection${NC}"
            python tests/02_video_analytics/object_detection.py \
                --video "$VIDEO_PATH" \
                --model yolov8m.pt \
                --device cuda \
                --save-results
            
            # 3. Tracking
            echo -e "\n${YELLOW}[3/4] Video Tracking${NC}"
            python tests/02_video_analytics/video_tracking.py \
                --video "$VIDEO_PATH" \
                --model yolov8m.pt \
                --device cuda \
                --save-results
            
            # 4. Model comparison
            echo -e "\n${YELLOW}[4/4] Model Comparison${NC}"
            python compare_detection_models.py \
                --video "$VIDEO_PATH" \
                --models yolov8n.pt yolov8s.pt yolov8m.pt \
                --device cuda \
                --max-frames 200 \
                --save
            
            echo ""
            echo -e "${GREEN}═══ TẤT CẢ TESTS HOÀN THÀNH ═══${NC}"
            echo ""
            ;;
        
        *)
            echo -e "${RED}✗ Lựa chọn không hợp lệ${NC}"
            exit 1
            ;;
    esac
    
else
    # REALTIME MODE (Webcam)
    case $choice in
        1)
            echo ""
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${BLUE}⚡ QUICK WEBCAM DEMO${NC}"
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            python quick_detection_demo.py \
                --webcam \
                --model yolov8n.pt \
                --device cuda \
                --camera "$CAMERA_ID" \
                --duration "$DURATION"
            ;;
        
        2)
            echo ""
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${BLUE}🎯 WEBCAM - CHỌN MODEL${NC}"
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            echo "Chọn model:"
            echo "  1) YOLOv8n (khuyến nghị - 80-100 FPS) ⭐"
            echo "  2) YOLOv8s (60-80 FPS)"
            echo "  3) YOLOv8m (40-60 FPS)"
            echo ""
            read -p "Lựa chọn [1-3]: " webcam_model
            
            case $webcam_model in
                1) MODEL="yolov8n.pt" ;;
                2) MODEL="yolov8s.pt" ;;
                3) MODEL="yolov8m.pt" ;;
                *) echo "Lựa chọn không hợp lệ"; exit 1 ;;
            esac
            
            echo ""
            echo -e "${GREEN}✓ Webcam với $MODEL trong ${DURATION}s${NC}"
            echo ""
            
            python quick_detection_demo.py \
                --webcam \
                --model "$MODEL" \
                --device cuda \
                --camera "$CAMERA_ID" \
                --duration "$DURATION"
            ;;
        
        3)
            echo ""
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${BLUE}📊 WEBCAM - SO SÁNH MODELS${NC}"
            echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            echo "Test YOLOv8n, YOLOv8s, YOLOv8m với webcam"
            echo "Mỗi model sẽ chạy ${DURATION}s"
            echo ""
            
            for model in "yolov8n.pt" "yolov8s.pt" "yolov8m.pt"; do
                echo -e "${YELLOW}Testing: $model${NC}"
                python quick_detection_demo.py \
                    --webcam \
                    --model "$model" \
                    --device cuda \
                    --camera "$CAMERA_ID" \
                    --duration "$DURATION"
                echo ""
            done
            
            echo -e "${GREEN}✓ Hoàn thành so sánh${NC}"
            ;;
        
        *)
            echo -e "${RED}✗ Lựa chọn không hợp lệ${NC}"
            exit 1
            ;;
    esac
fi

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                                                                  ║${NC}"
echo -e "${BLUE}║                    ✅ HOÀN THÀNH                                 ║${NC}"
echo -e "${BLUE}║                                                                  ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

if [[ "$TEST_MODE" == "video" ]]; then
    echo -e "${GREEN}📊 Kết quả:${NC}"
    echo "  • Video output: results/02_video_analytics/"
    echo "  • JSON metrics: results/"
    echo "  • Logs: results/logs/"
    echo ""
    echo -e "${CYAN}💡 Tips:${NC}"
    echo "  • Xem video output với player"
    echo "  • Phân tích JSON metrics"
    echo "  • So sánh kết quả giữa các models"
else
    echo -e "${GREEN}📊 Thống kê webcam:${NC}"
    echo "  • FPS trung bình đã hiển thị"
    echo "  • Đánh giá performance realtime"
fi

echo ""
echo -e "${CYAN}📚 Tài liệu:${NC}"
echo "  • Hướng dẫn đầy đủ: ${YELLOW}cat OBJECT_DETECTION_GUIDE.md${NC}"
echo "  • Tham khảo nhanh: ${YELLOW}cat DETECTION_QUICK_REF.md${NC}"
echo "  • Tổng quan: ${YELLOW}cat VIDEO_DETECTION_SUMMARY.md${NC}"
echo ""
echo -e "${MAGENTA}🎯 Chạy lại:${NC}"
echo "  ${YELLOW}./run_detection_tests.sh${NC}"
echo ""

