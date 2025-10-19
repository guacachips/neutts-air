"""
Encode reference audio to .pt file for faster TTS generation.
Usage: python encode_reference.py --ref_audio ../references/voice.mp3
"""
import os
import sys
import torch

# Add parent directory to path to import neuttsair
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from neuttsair.neutts import NeuTTSAir


def main(ref_audio_path, backbone="neuphonic/neutts-air"):
    if not os.path.exists(ref_audio_path):
        print(f"Error: Audio file not found: {ref_audio_path}")
        return None

    # Initialize NeuTTSAir
    print("Loading NeuTTS model...")
    tts = NeuTTSAir(
        backbone_repo=backbone,
        backbone_device="cpu",
        codec_repo="neuphonic/neucodec",
        codec_device="cpu"
    )

    # Encode reference audio
    print(f"Encoding reference audio: {ref_audio_path}")
    ref_codes = tts.encode_reference(ref_audio_path)

    # Save as .pt file (same name as audio, different extension)
    output_path = ref_audio_path.rsplit('.', 1)[0] + '.pt'
    torch.save(ref_codes, output_path)

    print(f"✓ Saved reference codes to: {output_path}")
    print(f"  File size: {os.path.getsize(output_path) / 1024:.1f} KB")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Encode reference audio to .pt file for faster voice cloning"
    )
    parser.add_argument(
        "--ref_audio",
        type=str,
        required=True,
        help="Path to reference audio file (e.g., ../references/voice.mp3)"
    )
    parser.add_argument(
        "--backbone",
        type=str,
        default="neuphonic/neutts-air",
        help="Model repo (default: neuphonic/neutts-air)"
    )
    args = parser.parse_args()

    main(
        ref_audio_path=args.ref_audio,
        backbone=args.backbone
    )
