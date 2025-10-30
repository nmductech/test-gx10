#!/usr/bin/env python3
"""
System Information Utility for ASUS GX10 Testing
Displays GPU, CPU, Memory, and other hardware information
"""

import platform
import sys
import json
from datetime import datetime

def get_system_info():
    """Collect comprehensive system information"""
    info = {
        "timestamp": datetime.now().isoformat(),
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "python": {
            "version": sys.version,
            "executable": sys.executable,
        }
    }
    
    # CPU Information
    try:
        import psutil
        info["cpu"] = {
            "physical_cores": psutil.cpu_count(logical=False),
            "total_cores": psutil.cpu_count(logical=True),
            "max_frequency": f"{psutil.cpu_freq().max:.2f} MHz" if psutil.cpu_freq() else "N/A",
            "current_frequency": f"{psutil.cpu_freq().current:.2f} MHz" if psutil.cpu_freq() else "N/A",
        }
    except ImportError:
        info["cpu"] = {"error": "psutil not installed"}
    
    # Memory Information
    try:
        import psutil
        mem = psutil.virtual_memory()
        info["memory"] = {
            "total": f"{mem.total / (1024**3):.2f} GB",
            "available": f"{mem.available / (1024**3):.2f} GB",
            "used": f"{mem.used / (1024**3):.2f} GB",
            "percentage": f"{mem.percent}%",
        }
    except ImportError:
        info["memory"] = {"error": "psutil not installed"}
    
    # GPU Information - PyTorch
    try:
        import torch
        info["pytorch"] = {
            "version": torch.__version__,
            "cuda_available": torch.cuda.is_available(),
        }
        
        if torch.cuda.is_available():
            info["pytorch"]["cuda_version"] = torch.version.cuda
            info["pytorch"]["cudnn_version"] = torch.backends.cudnn.version()
            info["pytorch"]["gpu_count"] = torch.cuda.device_count()
            
            gpus = []
            for i in range(torch.cuda.device_count()):
                gpu = {
                    "id": i,
                    "name": torch.cuda.get_device_name(i),
                    "memory_total": f"{torch.cuda.get_device_properties(i).total_memory / (1024**3):.2f} GB",
                    "memory_allocated": f"{torch.cuda.memory_allocated(i) / (1024**3):.2f} GB",
                    "memory_reserved": f"{torch.cuda.memory_reserved(i) / (1024**3):.2f} GB",
                }
                gpus.append(gpu)
            info["gpus"] = gpus
    except ImportError:
        info["pytorch"] = {"error": "PyTorch not installed"}
    
    # GPU Information - NVIDIA SMI
    try:
        import subprocess
        result = subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version,memory.total,memory.free,temperature.gpu,power.draw,power.limit', 
                               '--format=csv,noheader,nounits'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            nvidia_info = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    parts = [p.strip() for p in line.split(',')]
                    if len(parts) >= 7:
                        nvidia_info.append({
                            "name": parts[0],
                            "driver_version": parts[1],
                            "memory_total": f"{parts[2]} MB",
                            "memory_free": f"{parts[3]} MB",
                            "temperature": f"{parts[4]} °C",
                            "power_draw": f"{parts[5]} W",
                            "power_limit": f"{parts[6]} W",
                        })
            if nvidia_info:
                info["nvidia_smi"] = nvidia_info
    except (subprocess.SubprocessError, FileNotFoundError):
        pass  # nvidia-smi not available
    
    # TensorFlow (optional)
    try:
        import tensorflow as tf
        info["tensorflow"] = {
            "version": tf.__version__,
            "gpu_available": len(tf.config.list_physical_devices('GPU')) > 0,
            "gpu_devices": [dev.name for dev in tf.config.list_physical_devices('GPU')],
        }
    except ImportError:
        pass  # TensorFlow not installed
    
    return info


def print_system_info():
    """Print system information in a readable format"""
    info = get_system_info()
    
    print("=" * 80)
    print("ASUS GX10 SYSTEM INFORMATION")
    print("=" * 80)
    print(f"\nTimestamp: {info['timestamp']}\n")
    
    # Platform
    print("Platform Information:")
    print(f"  System: {info['platform']['system']}")
    print(f"  Release: {info['platform']['release']}")
    print(f"  Machine: {info['platform']['machine']}")
    print(f"  Processor: {info['platform']['processor']}")
    
    # Python
    print(f"\nPython:")
    print(f"  Version: {info['python']['version'].split()[0]}")
    print(f"  Executable: {info['python']['executable']}")
    
    # CPU
    print("\nCPU:")
    if "error" not in info.get("cpu", {}):
        print(f"  Physical Cores: {info['cpu']['physical_cores']}")
        print(f"  Total Cores: {info['cpu']['total_cores']}")
        print(f"  Max Frequency: {info['cpu']['max_frequency']}")
        print(f"  Current Frequency: {info['cpu']['current_frequency']}")
    else:
        print(f"  {info['cpu']['error']}")
    
    # Memory
    print("\nMemory:")
    if "error" not in info.get("memory", {}):
        print(f"  Total: {info['memory']['total']}")
        print(f"  Available: {info['memory']['available']}")
        print(f"  Used: {info['memory']['used']} ({info['memory']['percentage']})")
    else:
        print(f"  {info['memory']['error']}")
    
    # PyTorch & GPU
    print("\nPyTorch:")
    if "error" not in info.get("pytorch", {}):
        print(f"  Version: {info['pytorch']['version']}")
        print(f"  CUDA Available: {info['pytorch']['cuda_available']}")
        
        if info['pytorch']['cuda_available']:
            print(f"  CUDA Version: {info['pytorch']['cuda_version']}")
            print(f"  cuDNN Version: {info['pytorch']['cudnn_version']}")
            print(f"  GPU Count: {info['pytorch']['gpu_count']}")
            
            if 'gpus' in info:
                print("\nGPU Details (PyTorch):")
                for gpu in info['gpus']:
                    print(f"  GPU {gpu['id']}: {gpu['name']}")
                    print(f"    Total Memory: {gpu['memory_total']}")
                    print(f"    Allocated: {gpu['memory_allocated']}")
                    print(f"    Reserved: {gpu['memory_reserved']}")
        else:
            print("  ⚠️  WARNING: CUDA not available! Tests may run on CPU only.")
    else:
        print(f"  {info['pytorch']['error']}")
    
    # NVIDIA SMI
    if 'nvidia_smi' in info:
        print("\nGPU Details (nvidia-smi):")
        for gpu in info['nvidia_smi']:
            print(f"  {gpu['name']}")
            print(f"    Driver: {gpu['driver_version']}")
            print(f"    Memory: {gpu['memory_free']} / {gpu['memory_total']} MB free")
            print(f"    Temperature: {gpu['temperature']}")
            print(f"    Power: {gpu['power_draw']} / {gpu['power_limit']} W")
    
    # TensorFlow
    if 'tensorflow' in info:
        print("\nTensorFlow:")
        print(f"  Version: {info['tensorflow']['version']}")
        print(f"  GPU Available: {info['tensorflow']['gpu_available']}")
        if info['tensorflow']['gpu_devices']:
            print(f"  GPU Devices: {', '.join(info['tensorflow']['gpu_devices'])}")
    
    print("\n" + "=" * 80)
    
    return info


def save_system_info(output_file="results/system_info.json"):
    """Save system information to JSON file"""
    import os
    
    info = get_system_info()
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(info, f, indent=2)
    
    print(f"\n✓ System information saved to: {output_file}")
    
    return info


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Display ASUS GX10 system information")
    parser.add_argument("--save", action="store_true", help="Save to JSON file")
    parser.add_argument("--output", default="results/system_info.json", help="Output JSON file")
    
    args = parser.parse_args()
    
    info = print_system_info()
    
    if args.save:
        save_system_info(args.output)

