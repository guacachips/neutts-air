import requests
import argparse
import sys

SERVER_URL = "http://localhost:8000"


def check_server():
    try:
        response = requests.get(f"{SERVER_URL}/health", timeout=2)
        if response.status_code == 503:
            print("Error: Server is still loading models. Please wait...")
            sys.exit(1)
        elif response.status_code != 200:
            print(f"Error: Server health check failed (status {response.status_code})")
            sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to server. Is it running?")
        print("Start server with: ./start_server.sh")
        sys.exit(1)
    except requests.exceptions.Timeout:
        print("Error: Server health check timed out")
        sys.exit(1)


def generate_audio(text, ref_codes_path, ref_text_path, output_path):
    check_server()
    
    payload = {
        "text": text,
        "ref_codes_path": ref_codes_path,
        "ref_text_path": ref_text_path,
        "output_path": output_path
    }
    
    try:
        response = requests.post(f"{SERVER_URL}/generate", json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ {result['message']}")
            print(f"  Duration: {result['duration']}s")
        else:
            error = response.json()
            print(f"Error: {error['detail']}")
            sys.exit(1)
    
    except requests.exceptions.Timeout:
        print("Error: Request timed out (generation took too long)")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate audio using NeuTTS server (fast mode)")
    parser.add_argument("--text", type=str, required=True, help="Text to convert to speech")
    parser.add_argument("--ref_codes", type=str, required=True, help="Path to .pt file with encoded reference")
    parser.add_argument("--ref_text", type=str, required=True, help="Path to reference text file")
    parser.add_argument("--output", type=str, default="../output/generated.wav", help="Output audio file path")
    
    args = parser.parse_args()
    
    generate_audio(args.text, args.ref_codes, args.ref_text, args.output)
