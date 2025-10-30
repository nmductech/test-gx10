#!/usr/bin/env python3
"""
Stable Diffusion Test for ASUS GX10
Tests high-resolution image generation to stress unified memory
"""

import torch
import time
import argparse
import sys
import os
from pathlib import Path
import json

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.metrics import MetricsCollector


class StableDiffusionTest:
    """Test Stable Diffusion with various resolutions"""
    
    def __init__(self, model_name="stabilityai/stable-diffusion-2-1", device="cuda"):
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"
        self.pipe = None
        self.metrics = MetricsCollector("Stable Diffusion")
        
        print(f"Stable Diffusion Test")
        print(f"  Model: {model_name}")
        print(f"  Device: {self.device}")
    
    def load_model(self, enable_optimizations=True):
        """Load Stable Diffusion pipeline"""
        print("\nLoading Stable Diffusion model...")
        print("This may take a while on first run (downloading ~5GB model)...")
        
        try:
            from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
            
            # Load pipeline
            self.pipe = StableDiffusionPipeline.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                safety_checker=None,  # Disable for benchmarking
            )
            
            # Use faster scheduler
            self.pipe.scheduler = DPMSolverMultistepScheduler.from_config(
                self.pipe.scheduler.config
            )
            
            if self.device == "cuda":
                self.pipe = self.pipe.to("cuda")
                
                if enable_optimizations:
                    print("\nEnabling optimizations...")
                    
                    # Enable memory efficient attention
                    try:
                        self.pipe.enable_xformers_memory_efficient_attention()
                        print("  ✓ xFormers memory efficient attention enabled")
                    except:
                        print("  ⚠ xFormers not available")
                    
                    # Enable attention slicing for high resolution
                    self.pipe.enable_attention_slicing()
                    print("  ✓ Attention slicing enabled")
                    
                    # Enable VAE tiling for very high resolution
                    self.pipe.enable_vae_tiling()
                    print("  ✓ VAE tiling enabled")
                    
                    # Enable model CPU offload for lower memory usage (optional)
                    # self.pipe.enable_model_cpu_offload()
            
            print("\n✓ Model loaded successfully")
            
            # Warmup
            print("\nWarming up...")
            _ = self.pipe("test", num_inference_steps=1, output_type="latent")
            print("✓ Warmup complete")
            
        except ImportError:
            print("Error: diffusers not installed. Run: pip install diffusers")
            sys.exit(1)
        except Exception as e:
            print(f"Error loading model: {e}")
            sys.exit(1)
    
    def generate_image(self, prompt, height=512, width=512, num_inference_steps=50,
                      guidance_scale=7.5, seed=None):
        """
        Generate a single image
        
        Args:
            prompt: Text prompt
            height: Image height
            width: Image width
            num_inference_steps: Number of denoising steps
            guidance_scale: Guidance scale for classifier-free guidance
            seed: Random seed for reproducibility
        """
        if seed is not None:
            generator = torch.Generator(device=self.device).manual_seed(seed)
        else:
            generator = None
        
        # Get initial memory
        if self.device == "cuda":
            torch.cuda.reset_peak_memory_stats()
            torch.cuda.synchronize()
        
        start_time = time.time()
        
        # Generate
        output = self.pipe(
            prompt,
            height=height,
            width=width,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            generator=generator,
        )
        
        if self.device == "cuda":
            torch.cuda.synchronize()
        
        generation_time = time.time() - start_time
        
        # Get peak memory
        peak_memory_mb = 0
        if self.device == "cuda":
            peak_memory_mb = torch.cuda.max_memory_allocated() / (1024 ** 2)
        
        image = output.images[0]
        
        return {
            "image": image,
            "generation_time": generation_time,
            "peak_memory_mb": peak_memory_mb,
            "resolution": (width, height),
            "num_steps": num_inference_steps,
        }
    
    def benchmark_resolution(self, prompt, resolution, num_images=3, num_steps=50):
        """Benchmark a specific resolution"""
        
        width, height = resolution
        
        print(f"\n{'='*60}")
        print(f"Benchmarking: {width}x{height}")
        print(f"{'='*60}")
        
        results = []
        
        for i in range(num_images):
            print(f"\nGenerating image {i+1}/{num_images}...")
            
            result = self.generate_image(
                prompt=prompt,
                width=width,
                height=height,
                num_inference_steps=num_steps,
                seed=42 + i  # Different seed for each image
            )
            
            results.append(result)
            
            print(f"  Time: {result['generation_time']:.2f}s")
            print(f"  Memory: {result['peak_memory_mb']:.2f}MB")
            
            # Save image
            output_dir = f"results/04_image_generation/images/{width}x{height}"
            os.makedirs(output_dir, exist_ok=True)
            image_path = f"{output_dir}/image_{i+1}.png"
            result['image'].save(image_path)
            print(f"  Saved: {image_path}")
        
        # Calculate statistics
        import statistics
        times = [r['generation_time'] for r in results]
        memories = [r['peak_memory_mb'] for r in results]
        
        summary = {
            "resolution": f"{width}x{height}",
            "width": width,
            "height": height,
            "num_images": num_images,
            "num_steps": num_steps,
            "avg_time_s": statistics.mean(times),
            "min_time_s": min(times),
            "max_time_s": max(times),
            "avg_memory_mb": statistics.mean(memories),
            "peak_memory_mb": max(memories),
        }
        
        self.print_resolution_summary(summary)
        
        return summary
    
    def run_comprehensive_test(self, prompt, num_images_per_res=3, num_steps=50):
        """Run comprehensive resolution test"""
        
        print(f"\n{'='*60}")
        print("COMPREHENSIVE IMAGE GENERATION TEST")
        print(f"{'='*60}")
        print(f"Prompt: '{prompt}'")
        print(f"Images per resolution: {num_images_per_res}")
        print(f"Inference steps: {num_steps}")
        
        # Test resolutions
        resolutions = [
            (512, 512),
            (768, 768),
            (1024, 1024),
            (1536, 1536),
            (2048, 2048),
        ]
        
        all_results = []
        
        for resolution in resolutions:
            try:
                result = self.benchmark_resolution(
                    prompt=prompt,
                    resolution=resolution,
                    num_images=num_images_per_res,
                    num_steps=num_steps
                )
                all_results.append(result)
            except RuntimeError as e:
                if "out of memory" in str(e).lower():
                    print(f"\n✗ Out of memory at {resolution[0]}x{resolution[1]}")
                    print(f"  Maximum resolution: {resolutions[resolutions.index(resolution)-1]}")
                    break
                else:
                    raise
        
        # Overall summary
        self.print_overall_summary(all_results)
        
        return all_results
    
    def print_resolution_summary(self, summary):
        """Print summary for one resolution"""
        print(f"\nSummary for {summary['resolution']}:")
        print(f"  Avg Time: {summary['avg_time_s']:.2f}s")
        print(f"  Min Time: {summary['min_time_s']:.2f}s")
        print(f"  Max Time: {summary['max_time_s']:.2f}s")
        print(f"  Avg Memory: {summary['avg_memory_mb']:.2f}MB")
        print(f"  Peak Memory: {summary['peak_memory_mb']:.2f}MB")
    
    def print_overall_summary(self, results):
        """Print overall summary"""
        
        print(f"\n{'='*80}")
        print("OVERALL SUMMARY")
        print(f"{'='*80}")
        print(f"{'Resolution':<15} {'Avg Time':<12} {'Peak Memory':<15} {'Images/min':<12}")
        print(f"{'-'*80}")
        
        for result in results:
            images_per_min = 60.0 / result['avg_time_s'] if result['avg_time_s'] > 0 else 0
            print(f"{result['resolution']:<15} "
                  f"{result['avg_time_s']:<12.2f} "
                  f"{result['peak_memory_mb']:<15.2f} "
                  f"{images_per_min:<12.2f}")
        
        print(f"{'='*80}")
        
        # Evaluation
        self.evaluate_performance(results)
    
    def evaluate_performance(self, results):
        """Evaluate image generation performance"""
        
        print(f"\n{'='*60}")
        print("PERFORMANCE EVALUATION")
        print(f"{'='*60}")
        
        # Find 1024x1024 result
        res_1024 = next((r for r in results if r['width'] == 1024), None)
        if res_1024:
            time_1024 = res_1024['avg_time_s']
            print(f"\n1024x1024 Performance:")
            print(f"  Time: {time_1024:.2f}s")
            
            if time_1024 <= 5:
                print(f"  Rating: ✓ EXCELLENT (≤5s target)")
            elif time_1024 <= 10:
                print(f"  Rating: ✓ GOOD (≤10s target)")
            else:
                print(f"  Rating: ⚠ FAIR (>10s)")
        
        # Find 2048x2048 result
        res_2048 = next((r for r in results if r['width'] == 2048), None)
        if res_2048:
            time_2048 = res_2048['avg_time_s']
            print(f"\n2048x2048 Performance:")
            print(f"  Time: {time_2048:.2f}s")
            
            if time_2048 <= 15:
                print(f"  Rating: ✓ EXCELLENT (≤15s target)")
            elif time_2048 <= 30:
                print(f"  Rating: ✓ GOOD (≤30s target)")
            else:
                print(f"  Rating: ⚠ FAIR (>30s)")
        
        # Memory usage
        if results:
            max_memory = max(r['peak_memory_mb'] for r in results)
            max_res = max(results, key=lambda x: x['width'])
            
            print(f"\nMemory Usage:")
            print(f"  Peak: {max_memory:.2f}MB")
            print(f"  Max Resolution: {max_res['resolution']}")
            
            # Check if high resolution capable
            if max_res['width'] >= 2048:
                print(f"  Rating: ✓ EXCELLENT (2048+ capable)")
            elif max_res['width'] >= 1536:
                print(f"  Rating: ✓ GOOD (1536+ capable)")
            elif max_res['width'] >= 1024:
                print(f"  Rating: ✓ FAIR (1024+ capable)")
            else:
                print(f"  Rating: ⚠ Limited resolution capability")
        
        print(f"{'='*60}\n")
    
    def save_results(self, results, output_dir="results/04_image_generation"):
        """Save results"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/stable_diffusion_{timestamp}.json"
        
        # Remove image objects for JSON serialization
        results_to_save = []
        for r in results:
            r_copy = r.copy()
            r_copy.pop('image', None)
            results_to_save.append(r_copy)
        
        with open(output_file, 'w') as f:
            json.dump({
                "model": self.model_name,
                "device": self.device,
                "timestamp": timestamp,
                "results": results_to_save
            }, f, indent=2)
        
        print(f"✓ Results saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Stable Diffusion Test")
    parser.add_argument("--model", default="stabilityai/stable-diffusion-2-1",
                       help="Model name")
    parser.add_argument("--prompt", default="A beautiful landscape with mountains and a lake, highly detailed, 8k",
                       help="Generation prompt")
    parser.add_argument("--resolution", type=int, nargs=2, metavar=('WIDTH', 'HEIGHT'),
                       help="Single resolution to test (e.g., 1024 1024)")
    parser.add_argument("--num-images", type=int, default=3, help="Number of images per resolution")
    parser.add_argument("--steps", type=int, default=50, help="Inference steps")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--save", action="store_true", help="Save results")
    
    args = parser.parse_args()
    
    test = StableDiffusionTest(model_name=args.model, device=args.device)
    test.load_model()
    
    if args.resolution:
        # Test single resolution
        results = [test.benchmark_resolution(
            prompt=args.prompt,
            resolution=tuple(args.resolution),
            num_images=args.num_images,
            num_steps=args.steps
        )]
    else:
        # Comprehensive test
        results = test.run_comprehensive_test(
            prompt=args.prompt,
            num_images_per_res=args.num_images,
            num_steps=args.steps
        )
    
    if args.save:
        test.save_results(results)


if __name__ == "__main__":
    main()

