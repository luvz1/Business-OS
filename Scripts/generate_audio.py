"""
Generate a simple audio file for Kie.ai lip-sync testing.

Uses Windows SAPI speech synthesis (built-in) to create a WAV file,
then uploads it to catbox.moe for public hosting.
"""
import os
import subprocess
import sys
from pathlib import Path

import requests


def generate_audio_windows(text: str, output_path: Path) -> bool:
    """Generate audio using Windows PowerShell and .NET Speech API."""
    ps_script = f'''
Add-Type -AssemblyName System.Speech
$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speak.SetOutputToWaveFile("{output_path}")
$speak.Speak('{text}')
$speak.Dispose()
'''
    try:
        result = subprocess.run(
            ["powershell", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if output_path.exists() and output_path.stat().st_size > 1000:
            return True
        if result.stderr:
            print(f"  PowerShell stderr: {result.stderr[:200]}")
        return False
    except Exception as e:
        print(f"  Speech synthesis error: {e}")
        return False


def upload_audio(audio_path: Path) -> str | None:
    """Upload audio to catbox.moe, return public URL."""
    try:
        with open(audio_path, "rb") as f:
            resp = requests.post(
                "https://catbox.moe/user/api.php",
                data={"reqtype": "fileupload"},
                files={"fileToUpload": (audio_path.name, f, "audio/wav")},
                timeout=120,
            )
        if resp.status_code == 200:
            url = resp.text.strip()
            if url.startswith("http"):
                return url
        print(f"  Upload failed: {resp.status_code} {resp.text[:100]}")
        return None
    except Exception as e:
        print(f"  Upload error: {e}")
        return None


def main():
    output_dir = Path(__file__).resolve().parent.parent / "Businesses" / "Digital-Products-Business" / "Production" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_path = output_dir / "kie_narrator_audio.wav"

    # Script text for the avatar to speak
    script_text = (
        "The physiological sigh is the fastest way to reset your nervous system. "
        "Take a double inhale through your nose, then a long slow exhale through your mouth. "
        "Do this three times and feel the difference instantly. "
        "This technique is backed by Stanford neuroscience research."
    )

    print(f"Generating audio: {audio_path}")
    print(f"Script text: {script_text[:80]}...")

    if generate_audio_windows(script_text, audio_path):
        size_kb = audio_path.stat().st_size / 1024
        print(f"  Audio generated: {size_kb:.0f} KB")
    else:
        print("  Failed to generate audio")
        sys.exit(1)

    print("\nUploading audio...")
    url = upload_audio(audio_path)
    if url:
        # Save URL for other scripts
        url_file = audio_path.with_suffix(".url.txt")
        with open(url_file, "w") as f:
            f.write(url.strip())
        print(f"\n  Audio URL: {url}")
        print(f"  URL saved: {url_file}")
        return url
    else:
        print("  Failed to upload audio")
        sys.exit(1)


if __name__ == "__main__":
    main()
