#!/usr/bin/env python3
"""
Memory Stress Test for ASUS GX10
Tests maximum memory capacity with high-resolution image generation
"""

import torch
import time
import argparse
import sys
import os
from pathlib import Path
import json
import psutil

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))


class MemoryStressTest:
    """Memory stress test for unified memory"""
    
    def __init__(self, device="cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        
        print(f"Memory Stress Test")
        print(f"  Device: {self.device}")
        
        self.print_initial_memory()
    
    def print_initial_memory(self):
        """Print initial memory status"""
        print(f"\nInitial Memory Status:")
        
        if self.device == "cuda":
            for i in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(i)
                total = props.total_memory / (1024 ** 3)
                allocated = torch.cuda.memory_allocated(i) / (1024 ** 3)
                reserved = torch.cuda.memory_reserved(i) / (1024 ** 3)
                
                print(f"  GPU {i} ({torch.cuda.get_device_name(i)}):")
                print(f"    Total: {total:.2f}GB")
                print(f"    Allocated: {allocated:.2f}GB")
                print(f"    Reserved: {reserved:.2f}GB")
                print(f"    Free: {total - reserved:.2f}GB")
        
        # System RAM
        mem = psutil.virtual_memory()
        print(f"  System RAM:")
        print(f"    Total: {mem.total / (1024**3):.2f}GB")
        print(f"    Available: {mem.available / (1024**3):.2f}GB")
        print(f"    Used: {mem.used / (1024**3):.2f}GB ({mem.percent}%)")
    
    def test_stable_diffusion_memory(self, max_resolution=2048, step=256):
        """
        Test Stable Diffusion with increasing resolutions until OOM
        
        Args:
            max_resolution: Maximum resolution to try
            step: Resolution increment step
        """
        print(f"\n{'='*60}")
        print("STABLE DIFFUSION MEMORY STRESS TEST")
        print(f"{'='*60}")
        
        try:
            from diffusers import StableDiffusionPipeline
            
            print("\nLoading model...")
            pipe = StableDiffusionPipeline.from_pretrained(
                "stabilityai/stable-diffusion-2-1",
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                safety_checker=None,
            )
            
            if self.device == "cuda":
                pipe = pipe.to("cuda")
                pipe.enable_attention_slicing()
                pipe.enable_vae_tiling()
            
            print("✓ Model loaded")
            
            results = []
            current_res = 512
            
            while current_res <= max_resolution:
                print(f"\nTesting resolution: {current_res}x{current_res}")
                
                try:
                    if self.device == "cuda":
                        torch.cuda.reset_peak_memory_stats()
                        torch.cuda.synchronize()
                    
                    start_time = time.time()
                    
                    # Generate
                    output = pipe(
                        "test image",
                        height=current_res,
                        width=current_res,
                        num_inference_steps=20,  # Fewer steps for speed
                    )
                    
                    if self.device == "cuda":
                        torch.cuda.synchronize()
                    
                    generation_time = time.time() - start_time
                    
                    # Memory stats
                    if self.device == "cuda":
                        peak_memory = torch.cuda.max_memory_allocated() / (1024 ** 2)
                    else:
                        peak_memory = 0
                    
                    result = {
                        "resolution": current_res,
                        "success": True,
                        "time_s": generation_time,
                        "peak_memory_mb": peak_memory,
                    }
                    
                    results.append(result)
                    
                    print(f"  ✓ Success")
                    print(f"    Time: {generation_time:.2f}s")
                    print(f"    Peak Memory: {peak_memory:.2f}MB")
                    
                    # Save image
                    output_dir = "results/04_image_generation/memory_stress"
                    os.makedirs(output_dir, exist_ok=True)
                    output.images[0].save(f"{output_dir}/test_{current_res}x{current_res}.png")
                    
                    current_res += step
                    
                except RuntimeError as e:
                    if "out of memory" in str(e).lower():
                        print(f"  ✗ Out of Memory at {current_res}x{current_res}")
                        
                        result = {
                            "resolution": current_res,
                            "success": False,
                            "error": "OOM",
                        }
                        results.append(result)
                        
                        break
                    else:
                        raise
            
            self.print_sd_memory_results(results)
            
            return results
            
        except ImportError:
            print("Error: diffusers not installed")
            return []
    
    def test_tensor_allocation(self, start_size_gb=1, max_size_gb=32, step_gb=1):
        """
        Test raw tensor allocation to find memory limits
        
        Args:
            start_size_gb: Starting size in GB
            max_size_gb: Maximum size to try in GB
            step_gb: Increment step in GB
        """
        print(f"\n{'='*60}")
        print("TENSOR ALLOCATION MEMORY TEST")
        print(f"{'='*60}")
        
        results = []
        tensors = []  # Keep tensors alive
        current_size_gb = start_size_gb
        
        print(f"\nAllocating tensors in {step_gb}GB increments...")
        
        while current_size_gb <= max_size_gb:
            try:
                # Calculate tensor size
                # FP32: 4 bytes per element
                # 1GB = 1024^3 bytes = 1024^3 / 4 FP32 elements
                num_elements = int((step_gb * (1024 ** 3)) / 4)
                
                print(f"\nAllocating {current_size_gb}GB total ({step_gb}GB this iteration)...")
                
                if self.device == "cuda":
                    torch.cuda.reset_peak_memory_stats()
                
                tensor = torch.randn(num_elements, device=self.device)
                tensors.append(tensor)
                
                if self.device == "cuda":
                    allocated = torch.cuda.memory_allocated() / (1024 ** 3)
                    reserved = torch.cuda.memory_reserved() / (1024 ** 3)
                else:
                    allocated = 0
                    reserved = 0
                
                result = {
                    "total_size_gb": current_size_gb,
                    "success": True,
                    "allocated_gb": allocated,
                    "reserved_gb": reserved,
                }
                
                results.append(result)
                
                print(f"  ✓ Success")
                print(f"    Allocated: {allocated:.2f}GB")
                print(f"    Reserved: {reserved:.2f}GB")
                
                current_size_gb += step_gb
                
            except RuntimeError as e:
                if "out of memory" in str(e).lower():
                    print(f"  ✗ Out of Memory at {current_size_gb}GB")
                    
                    result = {
                        "total_size_gb": current_size_gb,
                        "success": False,
                        "error": "OOM",
                    }
                    results.append(result)
                    
                    break
                else:
                    raise
        
        # Clean up
        del tensors
        if self.device == "cuda":
            torch.cuda.empty_cache()
        
        self.print_tensor_results(results)
        
        return results
    
    def print_sd_memory_results(self, results):
        """Print Stable Diffusion memory results"""
        
        successful = [r for r in results if r['success']]
        
        if successful:
            max_res = max(r['resolution'] for r in successful)
            max_result = next(r for r in successful if r['resolution'] == max_res)
            
            print(f"\n{'='*60}")
            print("STABLE DIFFUSION MEMORY RESULTS")
            print(f"{'='*60}")
            print(f"\nMaximum Resolution: {max_res}x{max_res}")
            print(f"  Time: {max_result['time_s']:.2f}s")
            print(f"  Peak Memory: {max_result['peak_memory_mb']:.2f}MB ({max_result['peak_memory_mb']/1024:.2f}GB)")
            
            print(f"\nAll Successful Resolutions:")
            for r in successful:
                print(f"  {r['resolution']}x{r['resolution']}: "
                      f"{r['time_s']:.2f}s, {r['peak_memory_mb']:.2f}MB")
    
    def print_tensor_results(self, results):
        """Print tensor allocation results"""
        
        successful = [r for r in results if r['success']]
        
        if successful:
            max_size = max(r['total_size_gb'] for r in successful)
            
            print(f"\n{'='*60}")
            print("TENSOR ALLOCATION RESULTS")
            print(f"{'='*60}")
            print(f"\nMaximum Allocation: {max_size:.2f}GB")
            
            print(f"\nAllocation History:")
            for r in successful:
                print(f"  {r['total_size_gb']:.2f}GB: "
                      f"Allocated={r['allocated_gb']:.2f}GB, "
                      f"Reserved={r['reserved_gb']:.2f}GB")
    
    def run_comprehensive_test(self):
        """Run all memory stress tests"""
        
        print(f"\n{'='*60}")
        print("COMPREHENSIVE MEMORY STRESS TEST")
        print(f"{'='*60}")
        
        all_results = {}
        
        # Test 1: Tensor allocation
        print("\n=== TEST 1: RAW TENSOR ALLOCATION ===")
        tensor_results = self.test_tensor_allocation(start_size_gb=1, max_size_gb=32, step_gb=2)
        all_results['tensor_allocation'] = tensor_results
        
        # Clean up
        if self.device == "cuda":
            torch.cuda.empty_cache()
            time.sleep(2)
        
        # Test 2: Stable Diffusion
        print("\n=== TEST 2: STABLE DIFFUSION ===")
        sd_results = self.test_stable_diffusion_memory(max_resolution=3072, step=512)
        all_results['stable_diffusion'] = sd_results
        
        # Overall evaluation
        self.evaluate_memory_performance(all_results)
        
        return all_results
    
    def evaluate_memory_performance(self, results):
        """Evaluate memory performance"""
        
        print(f"\n{'='*60}")
        print("MEMORY PERFORMANCE EVALUATION")
        print(f"{'='*60}")
        
        # Tensor allocation
        if 'tensor_allocation' in results:
            tensor_results = results['tensor_allocation']
            successful = [r for r in tensor_results if r['success']]
            
            if successful:
                max_allocation = max(r['total_size_gb'] for r in successful)
                
                print(f"\nRaw Memory Capacity:")
                print(f"  Maximum Allocation: {max_allocation:.2f}GB")
                
                if max_allocation >= 16:
                    print(f"  Rating: ✓ EXCELLENT (≥16GB)")
                elif max_allocation >= 8:
                    print(f"  Rating: ✓ GOOD (≥8GB)")
                else:
                    print(f"  Rating: ⚠ LIMITED (<8GB)")
        
        # Stable Diffusion
        if 'stable_diffusion' in results:
            sd_results = results['stable_diffusion']
            successful = [r for r in sd_results if r['success']]
            
            if successful:
                max_res = max(r['resolution'] for r in successful)
                
                print(f"\nStable Diffusion Capacity:")
                print(f"  Maximum Resolution: {max_res}x{max_res}")
                
                if max_res >= 2048:
                    print(f"  Rating: ✓ EXCELLENT (≥2048x2048)")
                elif max_res >= 1536:
                    print(f"  Rating: ✓ GOOD (≥1536x1536)")
                elif max_res >= 1024:
                    print(f"  Rating: ✓ FAIR (≥1024x1024)")
                else:
                    print(f"  Rating: ⚠ LIMITED (<1024x1024)")
        
        print(f"{'='*60}\n")
    
    def save_results(self, results, output_dir="results/04_image_generation"):
        """Save results"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/memory_stress_{timestamp}.json"
        
        with open(output_file, 'w') as f:
            json.dump({
                "device": self.device,
                "timestamp": timestamp,
                "results": results
            }, f, indent=2)
        
        print(f"✓ Results saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Memory Stress Test")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--test", choices=["tensor", "stable_diffusion", "all"], default="all")
    parser.add_argument("--save", action="store_true")
    
    args = parser.parse_args()
    
    test = MemoryStressTest(device=args.device)
    
    if args.test == "tensor":
        results = {"tensor_allocation": test.test_tensor_allocation()}
    elif args.test == "stable_diffusion":
        results = {"stable_diffusion": test.test_stable_diffusion_memory()}
    else:
        results = test.run_comprehensive_test()
    
    if args.save:
        test.save_results(results)


if __name__ == "__main__":
    main()

