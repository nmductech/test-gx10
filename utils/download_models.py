#!/usr/bin/env python3
"""
Download Models for ASUS GX10 Testing
Pre-downloads all required models for faster test execution
"""

import os
import sys


def download_yolo_models():
    """Download YOLO models"""
    print("\n" + "="*60)
    print("Downloading YOLO Models")
    print("="*60)
    
    try:
        from ultralytics import YOLO
        
        models = ["yolov8n.pt", "yolov8m.pt"]
        
        for model_name in models:
            print(f"\nDownloading {model_name}...")
            try:
                model = YOLO(model_name)
                print(f"✓ {model_name} downloaded successfully")
            except Exception as e:
                print(f"✗ Error downloading {model_name}: {e}")
    
    except ImportError:
        print("✗ ultralytics not installed. Run: pip install ultralytics")


def download_stable_diffusion():
    """Download Stable Diffusion model"""
    print("\n" + "="*60)
    print("Downloading Stable Diffusion Model")
    print("="*60)
    print("Note: This will download ~5GB of data")
    
    try:
        from diffusers import StableDiffusionPipeline
        import torch
        
        print("\nDownloading stabilityai/stable-diffusion-2-1...")
        
        pipe = StableDiffusionPipeline.from_pretrained(
            "stabilityai/stable-diffusion-2-1",
            torch_dtype=torch.float16,
            safety_checker=None,
        )
        
        print("✓ Stable Diffusion downloaded successfully")
        
        del pipe
        
    except ImportError:
        print("✗ diffusers not installed. Run: pip install diffusers")
    except Exception as e:
        print(f"✗ Error downloading Stable Diffusion: {e}")


def download_nlp_models():
    """Download NLP models"""
    print("\n" + "="*60)
    print("Downloading NLP Models")
    print("="*60)
    
    try:
        from transformers import AutoModel, AutoTokenizer
        
        model_name = "bert-base-uncased"
        print(f"\nDownloading {model_name}...")
        
        model = AutoModel.from_pretrained(model_name)
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        print(f"✓ {model_name} downloaded successfully")
        
        del model, tokenizer
        
    except ImportError:
        print("✗ transformers not installed. Run: pip install transformers")
    except Exception as e:
        print(f"✗ Error downloading NLP models: {e}")


def download_vision_models():
    """Download vision models"""
    print("\n" + "="*60)
    print("Downloading Vision Models")
    print("="*60)
    
    try:
        import torchvision.models as models
        
        model_names = ["resnet50", "mobilenet_v2"]
        
        for model_name in model_names:
            print(f"\nDownloading {model_name}...")
            try:
                model_func = getattr(models, model_name)
                model = model_func(pretrained=True)
                print(f"✓ {model_name} downloaded successfully")
                del model
            except Exception as e:
                print(f"✗ Error downloading {model_name}: {e}")
    
    except ImportError:
        print("✗ torchvision not installed. Run: pip install torchvision")


def download_sample_data():
    """Download or create sample test data"""
    print("\n" + "="*60)
    print("Preparing Sample Test Data")
    print("="*60)
    
    os.makedirs("data/videos", exist_ok=True)
    os.makedirs("data/images", exist_ok=True)
    
    print("\n✓ Data directories created")
    print("\nNote: Please add your own test videos to data/videos/")
    print("      Or use your webcam for real-time tests")


def main():
    """Download all models"""
    print("="*60)
    print("ASUS GX10 Model Downloader")
    print("="*60)
    print("\nThis will download all required models for testing.")
    print("Total download size: ~10-15GB")
    print("\nPress Ctrl+C to cancel\n")
    
    try:
        # Download models
        download_yolo_models()
        download_vision_models()
        download_nlp_models()
        download_stable_diffusion()
        download_sample_data()
        
        print("\n" + "="*60)
        print("✓ All downloads complete!")
        print("="*60)
        print("\nYou can now run the tests:")
        print("  python run_all_tests.py")
        print("\n")
        
    except KeyboardInterrupt:
        print("\n\nDownload cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

