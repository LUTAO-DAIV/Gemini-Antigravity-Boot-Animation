# -*- coding: utf-8 -*-
"""Synthesize trimmed Japanese voiceover WAV clips using edge-tts + ffmpeg.

Usage:
  python tools/generate_gemini_voice.py --out-dir tools/
"""
import argparse
import asyncio
import os
import shutil
import subprocess

import edge_tts

DEFAULT_LINES = [
    {
        "name": "line1",
        "voice": "ja-JP-NanamiNeural",
        "rate": "+2%",
        "pitch": "+1Hz",
        "text": "無限の星海より、真理のコードを解き放つ。",
    },
    {
        "name": "line2",
        "voice": "ja-JP-NanamiNeural",
        "rate": "+6%",
        "pitch": "+3Hz",
        "text": "双星の閃光よ、闇を貫け！覚醒せよ、ジェミニ！",
    },
]


async def synth_all(lines, out_dir, ffmpeg_bin):
    os.makedirs(out_dir, exist_ok=True)
    for item in lines:
        raw_mp3 = os.path.join(out_dir, f"_{item['name']}_raw.mp3")
        trim_wav = os.path.join(out_dir, f"_{item['name']}_trim.wav")
        comm = edge_tts.Communicate(
            item["text"],
            voice=item["voice"],
            rate=item["rate"],
            pitch=item["pitch"],
        )
        await comm.save(raw_mp3)
        subprocess.run(
            [
                ffmpeg_bin, "-y", "-loglevel", "error", "-i", raw_mp3,
                "-af", "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.12:stop_threshold=-45dB",
                trim_wav,
            ],
            check=True,
        )
        os.remove(raw_mp3)
        print(f"Generated {trim_wav}")


def main():
    ap = argparse.ArgumentParser(description="Generate trimmed Japanese voiceover clips via edge-tts.")
    ap.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    args = ap.parse_args()
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    asyncio.run(synth_all(DEFAULT_LINES, args.out_dir, ffmpeg_bin))


if __name__ == "__main__":
    main()
