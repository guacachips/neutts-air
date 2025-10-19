"""
Generate audio using pre-encoded .pt reference files (faster than encoding each time).
Usage: python generate_audio.py --text "Hello world" --ref_codes ../references/myvoice.pt --ref_text ../references/myvoice.txt
"""
import os
import sys
import torch
import soundfile as sf

# Add parent directory to path to import neuttsair
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from neuttsair.neutts import NeuTTSAir


def main(input_text, ref_codes_path, ref_text_path, backbone="neuphonic/neutts-air", output_path="../output/generated.wav"):
    # Validate inputs
    if not os.path.exists(ref_codes_path):
        print(f"Error: Reference codes file not found: {ref_codes_path}")
        return None
    
    if not os.path.exists(ref_text_path):
        print(f"Error: Reference text file not found: {ref_text_path}")
        return None

    # Initialize NeuTTSAir
    print("Loading NeuTTS model...")
    tts = NeuTTSAir(
        backbone_repo=backbone,
        backbone_device="cpu",
        codec_repo="neuphonic/neucodec",
        codec_device="cpu"
    )

    # Load pre-encoded reference codes (fast!)
    print(f"Loading pre-encoded reference: {ref_codes_path}")
    ref_codes = torch.load(ref_codes_path)

    # Load reference text
    with open(ref_text_path, "r") as f:
        ref_text = f.read().strip()

    # Generate audio
    print(f"Generating audio for: '{input_text}'")
    wav = tts.infer(input_text, ref_codes, ref_text)

    # Save output
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    sf.write(output_path, wav, 24000)

    print(f"✓ Audio saved to: {output_path}")
    print(f"  Duration: {len(wav) / 24000:.2f}s")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate audio using pre-encoded .pt reference files"
    )
    parser.add_argument(
        "--text",
        type=str,
        required=True,
        help="Text to convert to speech"
    )
    parser.add_argument(
        "--ref_codes",
        type=str,
        required=True,
        help="Path to .pt file with encoded reference (e.g., ../references/myvoice.pt)"
    )
    parser.add_argument(
        "--ref_text",
        type=str,
        required=True,
        help="Path to reference text file (e.g., ../references/myvoice.txt)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="../output/generated.wav",
        help="Output audio file path (default: ../output/generated.wav)"
    )
    parser.add_argument(
        "--backbone",
        type=str,
        default="neuphonic/neutts-air",
        help="Model repo (default: neuphonic/neutts-air)"
    )
    args = parser.parse_args()

    main(
        input_text=args.text,
        ref_codes_path=args.ref_codes,
        ref_text_path=args.ref_text,
        backbone=args.backbone,
        output_path=args.output
    )
