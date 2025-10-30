#!/usr/bin/env python3
"""
Run All Tests for ASUS GX10
Master script to execute all test cases and generate comprehensive report
"""

import argparse
import sys
import os
import json
from datetime import datetime
from pathlib import Path

# Add to path
sys.path.append(str(Path(__file__).parent))

from utils.system_info import get_system_info
from utils.report_generator import ReportGenerator


class TestRunner:
    """Run all ASUS GX10 tests"""
    
    def __init__(self, output_dir="results"):
        self.output_dir = output_dir
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "system_info": {},
            "tests": {}
        }
        
        os.makedirs(output_dir, exist_ok=True)
    
    def collect_system_info(self):
        """Collect system information"""
        print("\n" + "="*80)
        print("COLLECTING SYSTEM INFORMATION")
        print("="*80)
        
        self.results["system_info"] = get_system_info()
        
        # Save system info
        with open(f"{self.output_dir}/system_info.json", 'w') as f:
            json.dump(self.results["system_info"], f, indent=2)
    
    def run_realtime_tests(self, args):
        """Run real-time processing tests"""
        print("\n" + "="*80)
        print("TEST 1: REAL-TIME PROCESSING")
        print("="*80)
        
        test_results = {}
        
        # Latency benchmark
        print("\n--- Running Latency Benchmark ---")
        try:
            from tests.realtime_processing.latency_benchmark import LatencyBenchmark
            
            benchmark = LatencyBenchmark(device=args.device)
            benchmark.load_model()
            results = benchmark.run_comprehensive_benchmark(iterations=args.iterations)
            
            test_results["latency_benchmark"] = results
            
            if args.save:
                benchmark.save_results(results)
        
        except Exception as e:
            print(f"✗ Error running latency benchmark: {e}")
            test_results["latency_benchmark"] = {"error": str(e)}
        
        self.results["tests"]["realtime"] = test_results
        
        return test_results
    
    def run_video_analytics_tests(self, args):
        """Run video analytics tests"""
        print("\n" + "="*80)
        print("TEST 2: VIDEO ANALYTICS")
        print("="*80)
        
        test_results = {}
        
        # Check if test video exists
        test_video = "data/videos/sample.mp4"
        
        if not os.path.exists(test_video):
            print(f"\n⚠ Test video not found: {test_video}")
            print("Skipping video analytics tests")
            print("To run these tests, place a test video at data/videos/sample.mp4")
            test_results["skipped"] = "No test video available"
        else:
            # Object detection
            print("\n--- Running Object Detection ---")
            try:
                from tests.video_analytics.object_detection import ObjectDetectionTest
                
                test = ObjectDetectionTest(device=args.device)
                test.load_model()
                results = test.detect_video(test_video, save_output=args.save)
                
                test_results["object_detection"] = results
                
                if args.save:
                    test.save_results(results)
            
            except Exception as e:
                print(f"✗ Error running object detection: {e}")
                test_results["object_detection"] = {"error": str(e)}
        
        self.results["tests"]["video_analytics"] = test_results
        
        return test_results
    
    def run_fp4_tests(self, args):
        """Run FP4 inference tests"""
        print("\n" + "="*80)
        print("TEST 3: FP4/INT4 INFERENCE")
        print("="*80)
        
        test_results = {}
        
        # Quantization test
        print("\n--- Running Quantization Benchmark ---")
        try:
            from tests.fp4_inference.model_quantization import ModelQuantizationTest
            
            test = ModelQuantizationTest(device=args.device)
            test.load_models()
            results = test.run_comparison(
                batch_sizes=[1, 4, 8],
                iterations=args.iterations
            )
            
            test_results["quantization"] = results
            
            if args.save:
                test.save_results(results)
        
        except Exception as e:
            print(f"✗ Error running quantization test: {e}")
            test_results["quantization"] = {"error": str(e)}
        
        self.results["tests"]["fp4_inference"] = test_results
        
        return test_results
    
    def run_image_generation_tests(self, args):
        """Run image generation tests"""
        print("\n" + "="*80)
        print("TEST 4: HIGH-RESOLUTION IMAGE GENERATION")
        print("="*80)
        
        test_results = {}
        
        # Stable Diffusion test
        print("\n--- Running Stable Diffusion Test ---")
        try:
            from tests.image_generation.stable_diffusion_test import StableDiffusionTest
            
            test = StableDiffusionTest(device=args.device)
            test.load_model()
            
            results = test.run_comprehensive_test(
                prompt="A beautiful landscape with mountains, highly detailed",
                num_images_per_res=args.num_images,
                num_steps=args.sd_steps
            )
            
            test_results["stable_diffusion"] = results
            
            if args.save:
                test.save_results(results)
        
        except Exception as e:
            print(f"✗ Error running Stable Diffusion test: {e}")
            test_results["stable_diffusion"] = {"error": str(e)}
        
        self.results["tests"]["image_generation"] = test_results
        
        return test_results
    
    def generate_report(self, output_file=None):
        """Generate final report"""
        print("\n" + "="*80)
        print("GENERATING REPORT")
        print("="*80)
        
        # Save JSON results
        json_file = f"{self.output_dir}/full_results.json"
        with open(json_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"\n✓ JSON results saved: {json_file}")
        
        # Generate HTML report
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"{self.output_dir}/test_report_{timestamp}.html"
        
        try:
            generator = ReportGenerator(output_dir=f"{self.output_dir}/reports")
            generator.generate_html_report(self.results, output_file)
        except Exception as e:
            print(f"⚠ Could not generate HTML report: {e}")
        
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        
        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        
        for test_name, test_results in self.results["tests"].items():
            if test_results:
                total_tests += 1
                if "error" in str(test_results) or "skipped" in str(test_results):
                    failed_tests += 1
                else:
                    passed_tests += 1
        
        print(f"\nTotal Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed/Skipped: {failed_tests}")
        
        print("\nTest Details:")
        for test_name, test_results in self.results["tests"].items():
            status = "✓ PASS" if "error" not in str(test_results) and "skipped" not in str(test_results) else "✗ FAIL/SKIP"
            print(f"  {test_name}: {status}")
        
        print("\n" + "="*80)
        print("TESTING COMPLETE!")
        print("="*80)
        print(f"\nResults saved in: {self.output_dir}/")
        print("\nView the full report:")
        print(f"  JSON: {self.output_dir}/full_results.json")
        print(f"  HTML: {self.output_dir}/test_report_*.html")
        print("\n")


def main():
    parser = argparse.ArgumentParser(description="Run All ASUS GX10 Tests")
    
    # General options
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"],
                       help="Device to use for testing")
    parser.add_argument("--output", default="results",
                       help="Output directory for results")
    parser.add_argument("--save", action="store_true",
                       help="Save detailed results for each test")
    
    # Test selection
    parser.add_argument("--tests", nargs="+",
                       choices=["realtime", "video", "fp4", "image", "all"],
                       default=["all"],
                       help="Which tests to run")
    
    # Test parameters
    parser.add_argument("--iterations", type=int, default=100,
                       help="Iterations for benchmarks")
    parser.add_argument("--num-images", type=int, default=3,
                       help="Images per resolution for image generation")
    parser.add_argument("--sd-steps", type=int, default=50,
                       help="Stable Diffusion inference steps")
    
    args = parser.parse_args()
    
    # Expand "all" tests
    if "all" in args.tests:
        args.tests = ["realtime", "video", "fp4", "image"]
    
    print("="*80)
    print("ASUS GX10 COMPREHENSIVE TEST SUITE")
    print("="*80)
    print(f"\nDevice: {args.device}")
    print(f"Tests: {', '.join(args.tests)}")
    print(f"Output: {args.output}")
    print("\n")
    
    # Create test runner
    runner = TestRunner(output_dir=args.output)
    
    # Collect system info
    runner.collect_system_info()
    
    # Run selected tests
    if "realtime" in args.tests:
        runner.run_realtime_tests(args)
    
    if "video" in args.tests:
        runner.run_video_analytics_tests(args)
    
    if "fp4" in args.tests:
        runner.run_fp4_tests(args)
    
    if "image" in args.tests:
        runner.run_image_generation_tests(args)
    
    # Generate report
    runner.generate_report()


if __name__ == "__main__":
    main()

