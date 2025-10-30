#!/usr/bin/env python3
"""
Report Generator for ASUS GX10 Testing
Generates HTML reports from test results
"""

import json
import os
from datetime import datetime
from pathlib import Path


class ReportGenerator:
    """Generate HTML test reports"""
    
    def __init__(self, output_dir="results/reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_html_report(self, results_data, output_file=None):
        """
        Generate HTML report from test results
        
        Args:
            results_data: Dictionary containing all test results
            output_file: Output HTML file path
        """
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"{self.output_dir}/test_report_{timestamp}.html"
        
        html_content = self._generate_html(results_data)
        
        with open(output_file, 'w') as f:
            f.write(html_content)
        
        print(f"✓ HTML report generated: {output_file}")
        
        return output_file
    
    def _generate_html(self, data):
        """Generate HTML content"""
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ASUS GX10 Test Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 15px;
            margin-bottom: 30px;
        }}
        
        h2 {{
            color: #34495e;
            margin-top: 40px;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #ecf0f1;
        }}
        
        h3 {{
            color: #555;
            margin-top: 25px;
            margin-bottom: 15px;
        }}
        
        .info-box {{
            background: #ecf0f1;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        
        .info-box p {{
            margin: 5px 0;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: white;
        }}
        
        th {{
            background: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 10px 12px;
            border-bottom: 1px solid #ecf0f1;
        }}
        
        tr:hover {{
            background: #f8f9fa;
        }}
        
        .metric {{
            display: inline-block;
            margin: 10px 20px 10px 0;
        }}
        
        .metric-label {{
            font-weight: bold;
            color: #555;
        }}
        
        .metric-value {{
            color: #2c3e50;
            font-size: 1.2em;
        }}
        
        .status-excellent {{
            color: #27ae60;
            font-weight: bold;
        }}
        
        .status-good {{
            color: #2ecc71;
            font-weight: bold;
        }}
        
        .status-fair {{
            color: #f39c12;
            font-weight: bold;
        }}
        
        .status-poor {{
            color: #e74c3c;
            font-weight: bold;
        }}
        
        .progress-bar {{
            width: 100%;
            height: 30px;
            background: #ecf0f1;
            border-radius: 15px;
            overflow: hidden;
            margin: 10px 0;
        }}
        
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #3498db, #2ecc71);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }}
        
        .summary-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            margin: 20px 0;
        }}
        
        .summary-card h3 {{
            color: white;
            margin-top: 0;
        }}
        
        footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ecf0f1;
            text-align: center;
            color: #7f8c8d;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 ASUS GX10 Performance Test Report</h1>
        
        <div class="info-box">
            <p><strong>Generated:</strong> {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            <p><strong>Device:</strong> {data.get('device', 'N/A')}</p>
            <p><strong>System:</strong> {data.get('system_info', 'N/A')}</p>
        </div>
        
        {self._generate_summary_section(data)}
        {self._generate_realtime_section(data.get('realtime', {{}}))}
        {self._generate_video_analytics_section(data.get('video_analytics', {{}}))}
        {self._generate_fp4_section(data.get('fp4_inference', {{}}))}
        {self._generate_image_gen_section(data.get('image_generation', {{}}))}
        
        <footer>
            <p>ASUS GX10 Testing Suite © 2025</p>
        </footer>
    </div>
</body>
</html>"""
        
        return html
    
    def _generate_summary_section(self, data):
        """Generate summary section"""
        return """
        <div class="summary-card">
            <h3>📊 Overall Summary</h3>
            <p>All test cases have been executed. See detailed results below.</p>
        </div>
        """
    
    def _generate_realtime_section(self, data):
        """Generate real-time processing section"""
        if not data:
            return ""
        
        fps = data.get('avg_fps', 0)
        latency = data.get('avg_latency_ms', 0)
        
        status = self._get_fps_status(fps)
        
        return f"""
        <h2>⚡ Real-Time Processing</h2>
        <div class="metric">
            <span class="metric-label">Average FPS:</span>
            <span class="metric-value {status}">{fps:.1f}</span>
        </div>
        <div class="metric">
            <span class="metric-label">Average Latency:</span>
            <span class="metric-value">{latency:.2f}ms</span>
        </div>
        <div class="progress-bar">
            <div class="progress-fill" style="width: {min(fps/60*100, 100):.0f}%">
                {fps:.1f} / 60 FPS
            </div>
        </div>
        """
    
    def _generate_video_analytics_section(self, data):
        """Generate video analytics section"""
        if not data:
            return ""
        
        return f"""
        <h2>🎥 Video Analytics</h2>
        <p>Detection and tracking performance metrics.</p>
        """
    
    def _generate_fp4_section(self, data):
        """Generate FP4 inference section"""
        if not data:
            return ""
        
        return f"""
        <h2>⚡ FP4 Inference</h2>
        <p>Quantized inference performance.</p>
        """
    
    def _generate_image_gen_section(self, data):
        """Generate image generation section"""
        if not data:
            return ""
        
        return f"""
        <h2>🎨 Image Generation</h2>
        <p>High-resolution image generation results.</p>
        """
    
    def _get_fps_status(self, fps):
        """Get status class for FPS"""
        if fps >= 60:
            return "status-excellent"
        elif fps >= 30:
            return "status-good"
        elif fps >= 20:
            return "status-fair"
        else:
            return "status-poor"


def main():
    """Example usage"""
    generator = ReportGenerator()
    
    # Example data
    example_data = {
        "device": "CUDA (NVIDIA RTX 4090)",
        "system_info": "Ubuntu 22.04, Python 3.10",
        "realtime": {
            "avg_fps": 45.2,
            "avg_latency_ms": 22.1
        }
    }
    
    generator.generate_html_report(example_data)


if __name__ == "__main__":
    main()

