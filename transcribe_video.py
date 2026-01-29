#!/usr/bin/env python3
"""
Video Transcription Script
Transcribes video/audio files to text using OpenAI Whisper with GPU acceleration.
Optimized for NVIDIA GPUs with CUDA support.
"""

import argparse
import sys
import os
from pathlib import Path
import torch

try:
    import whisper
except ImportError:
    print("Error: openai-whisper is not installed. Run: pip install openai-whisper")
    sys.exit(1)


def check_gpu(force_cpu: bool = False):
    """Check CUDA availability and print GPU info."""
    if force_cpu:
        print("Forcing CPU mode (--cpu flag)")
        return False
    
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        cuda_arch = torch.cuda.get_device_capability(0)
        print(f"GPU detected: {gpu_name}")
        print(f"GPU memory: {gpu_memory:.1f} GB")
        print(f"CUDA version: {torch.version.cuda}")
        print(f"GPU compute capability: sm_{cuda_arch[0]}{cuda_arch[1]}")
        
        # Check if PyTorch supports this GPU architecture
        # Blackwell is sm_100, current stable PyTorch only supports up to sm_89 (Ada)
        if cuda_arch[0] >= 10:
            print(f"\nWarning: Blackwell GPU (sm_{cuda_arch[0]}{cuda_arch[1]}) detected.")
            print("Current PyTorch may not have kernels for this architecture.")
            print("Attempting GPU anyway - if it fails, use --cpu flag.")
        return True
    else:
        print("Warning: CUDA not available. Using CPU (slower).")
        return False


def transcribe_video(input_file: str, output_file: str = None, model_name: str = "medium",
                     language: str = None, task: str = "transcribe", 
                     output_format: str = "txt", verbose: bool = False,
                     force_cpu: bool = False) -> str:
    """
    Transcribe a video/audio file to text using Whisper.
    
    Args:
        input_file: Path to the video/audio file
        output_file: Path for output transcript (default: input_file with new extension)
        model_name: Whisper model size (tiny, base, small, medium, large, large-v2, large-v3)
        language: Source language code (auto-detect if None)
        task: 'transcribe' or 'translate' (translate to English)
        output_format: Output format - 'txt', 'srt', 'vtt', 'json'
        verbose: Print transcription progress
    
    Returns:
        Path to the output transcript file
    """
    input_path = Path(input_file).expanduser().resolve()
    
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)
    
    # Determine output path
    if output_file:
        output_path = Path(output_file).expanduser().resolve()
    else:
        output_path = input_path.with_suffix(f".{output_format}")
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Check GPU and set device
    use_gpu = check_gpu(force_cpu=force_cpu)
    device = "cuda" if use_gpu else "cpu"
    
    # For large models on GPU, use FP16 for better performance
    fp16 = use_gpu
    
    print(f"\nLoading Whisper model '{model_name}' on {device}...")
    model = whisper.load_model(model_name, device=device)
    
    print(f"Transcribing: {input_path}")
    print("This may take a while depending on video length...")
    
    # Transcription options
    transcribe_options = {
        "task": task,
        "fp16": fp16,
        "verbose": verbose,
    }
    
    if language:
        transcribe_options["language"] = language
    
    # Run transcription
    result = model.transcribe(str(input_path), **transcribe_options)
    
    # Save output based on format
    if output_format == "txt":
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result["text"])
    
    elif output_format == "srt":
        write_srt(result["segments"], output_path)
    
    elif output_format == "vtt":
        write_vtt(result["segments"], output_path)
    
    elif output_format == "json":
        import json
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
    
    detected_lang = result.get("language", "unknown")
    print(f"\nDetected language: {detected_lang}")
    print(f"Transcript saved to: {output_path}")
    
    return str(output_path)


def format_timestamp(seconds: float, use_comma: bool = True) -> str:
    """Convert seconds to SRT/VTT timestamp format."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    
    separator = "," if use_comma else "."
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{separator}{millis:03d}"


def write_srt(segments: list, output_path: Path):
    """Write segments to SRT subtitle format."""
    with open(output_path, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments, start=1):
            start = format_timestamp(segment["start"], use_comma=True)
            end = format_timestamp(segment["end"], use_comma=True)
            text = segment["text"].strip()
            f.write(f"{i}\n{start} --> {end}\n{text}\n\n")


def write_vtt(segments: list, output_path: Path):
    """Write segments to WebVTT subtitle format."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("WEBVTT\n\n")
        for segment in segments:
            start = format_timestamp(segment["start"], use_comma=False)
            end = format_timestamp(segment["end"], use_comma=False)
            text = segment["text"].strip()
            f.write(f"{start} --> {end}\n{text}\n\n")


def list_models():
    """Print available Whisper models with descriptions."""
    models = [
        ("tiny", "~39M params, fastest, lowest accuracy"),
        ("base", "~74M params, fast, basic accuracy"),
        ("small", "~244M params, good balance"),
        ("medium", "~769M params, good accuracy (recommended)"),
        ("large", "~1550M params, best accuracy, slowest"),
        ("large-v2", "~1550M params, improved large model"),
        ("large-v3", "~1550M params, latest large model"),
    ]
    print("Available Whisper models:")
    for name, desc in models:
        print(f"  {name:12} - {desc}")


def main():
    parser = argparse.ArgumentParser(
        description='Transcribe video/audio to text using Whisper with GPU acceleration',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s video.mp4
  %(prog)s -m large-v3 video.mp4
  %(prog)s -f srt -o subtitles.srt video.mp4
  %(prog)s --translate video.mp4  # Translate to English
  %(prog)s -l ja video.mp4        # Specify Japanese source
        """
    )
    parser.add_argument('input', nargs='?', help='Input video/audio file')
    parser.add_argument('-o', '--output', help='Output transcript file')
    parser.add_argument('-m', '--model', default='medium',
                        choices=['tiny', 'base', 'small', 'medium', 'large', 'large-v2', 'large-v3'],
                        help='Whisper model size (default: medium)')
    parser.add_argument('-l', '--language', help='Source language code (auto-detect if not specified)')
    parser.add_argument('-f', '--format', choices=['txt', 'srt', 'vtt', 'json'], default='txt',
                        help='Output format (default: txt)')
    parser.add_argument('--translate', action='store_true',
                        help='Translate to English instead of transcribe')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Print transcription progress')
    parser.add_argument('--list-models', action='store_true',
                        help='List available Whisper models')
    parser.add_argument('--check-gpu', action='store_true',
                        help='Check GPU/CUDA availability and exit')
    parser.add_argument('--cpu', action='store_true',
                        help='Force CPU mode (use if GPU fails on Blackwell)')
    
    args = parser.parse_args()
    
    if args.list_models:
        list_models()
        sys.exit(0)
    
    if args.check_gpu:
        check_gpu()
        sys.exit(0)
    
    if not args.input:
        parser.print_help()
        sys.exit(1)
    
    task = "translate" if args.translate else "transcribe"
    
    transcribe_video(
        input_file=args.input,
        output_file=args.output,
        model_name=args.model,
        language=args.language,
        task=task,
        output_format=args.format,
        verbose=args.verbose,
        force_cpu=args.cpu
    )


if __name__ == '__main__':
    main()
