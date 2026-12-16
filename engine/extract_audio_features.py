"""Recorta o trecho da música e extrai RMS, dB, graves, transientes, FFT 32 bandas e waveform 48pts por frame."""

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, r"D:\Documents\DevNoleto-YouTube-Studio\_studio\scripts")
from studio_env import get_ffmpeg  # noqa: E402

FFMPEG = get_ffmpeg()


def process_song(song_dir: Path):
    spec = json.loads((song_dir / "spec.json").read_text(encoding="utf-8"))
    start = float(spec["audio_start"])
    dur = float(spec["duration"])
    fps = int(spec["fps"])
    n_frames = int(round(dur * fps))

    full_wav = song_dir / "full_track.wav"
    clip_wav = song_dir / "clip.wav"
    clip_mp3 = song_dir / "clip.mp3"

    af = f"afade=t=in:st=0:d=0.12,afade=t=out:st={max(0.1, dur - 0.55):.2f}:d=0.55"
    subprocess.run(
        [FFMPEG, "-y", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(full_wav), "-af", af, "-ar", "44100", "-ac", "2", str(clip_wav)],
        check=True, capture_output=True,
    )
    subprocess.run(
        [FFMPEG, "-y", "-i", str(clip_wav), "-b:a", "256k", str(clip_mp3)],
        check=True, capture_output=True,
    )

    with wave.open(str(clip_wav), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        mono = raw.reshape(-1, ch).mean(axis=1)

    hop = sr / fps
    win_n = 2048
    hann = np.hanning(win_n)
    freqs = np.fft.rfftfreq(win_n, d=1.0 / sr)
    edges = np.geomspace(50, 10000, 33)

    rms_list, peak_list, bass_list, snare_list, vocal_list, bands_list, wave_list = [], [], [], [], [], [], []

    for f in range(n_frames):
        center = int(f * hop)
        s0 = max(0, center - win_n // 2)
        seg = mono[s0 : s0 + win_n]
        if len(seg) < win_n:
            seg = np.pad(seg, (0, win_n - len(seg)))
        rms_list.append(float(np.sqrt(np.mean(seg ** 2))))
        peak_list.append(float(np.max(np.abs(seg))))

        # 48 pontos de waveform real para o osciloscópio de voz
        wseg = seg[win_n // 2 - 384 : win_n // 2 + 384]
        wpts = wseg.reshape(48, -1).mean(axis=1)
        wave_list.append([round(float(np.clip(x * 1.4, -1.0, 1.0)), 3) for x in wpts])

        mag = np.abs(np.fft.rfft(seg * hann))
        bass_list.append(float(np.mean(mag[(freqs >= 45) & (freqs <= 150)])))
        snare_list.append(float(np.mean(mag[(freqs >= 180) & (freqs <= 2400)])))
        vocal_list.append(float(np.mean(mag[(freqs >= 350) & (freqs <= 3800)])))

        bvals = []
        for i in range(32):
            m = (freqs >= edges[i]) & (freqs < edges[i + 1])
            bvals.append(float(np.mean(mag[m])) if np.any(m) else 0.0)
        bands_list.append(bvals)

    rms_arr = np.array(rms_list, dtype=np.float32)
    peak_arr = np.array(peak_list, dtype=np.float32)
    bass_arr = np.array(bass_list, dtype=np.float32)
    snare_arr = np.array(snare_list, dtype=np.float32)
    vocal_arr = np.array(vocal_list, dtype=np.float32)
    bands_arr = np.array(bands_list, dtype=np.float32)

    rms_norm = np.clip(rms_arr / (np.percentile(rms_arr, 98) + 1e-6), 0.0, 1.0)
    bass_norm = np.clip(bass_arr / (np.percentile(bass_arr, 98) + 1e-6), 0.0, 1.0)
    snare_norm = np.clip(snare_arr / (np.percentile(snare_arr, 98) + 1e-6), 0.0, 1.0)
    vocal_norm = np.clip(vocal_arr / (np.percentile(vocal_arr, 98) + 1e-6), 0.0, 1.0)
    db_arr = np.clip(20.0 * np.log10(peak_arr + 1e-4), -48.0, 0.0)

    combined = 0.65 * bass_norm + 0.35 * snare_norm
    flux = np.zeros(n_frames, dtype=np.float32)
    for i in range(1, n_frames):
        flux[i] = max(0.0, combined[i] - combined[i - 1])
    flux_norm = np.clip(flux / (np.percentile(flux, 95) + 1e-6), 0.0, 1.0)

    impact = np.zeros(n_frames, dtype=np.float32)
    cur = 0.0
    for i in range(n_frames):
        if flux_norm[i] > 0.32:
            cur = max(cur, float(flux_norm[i]))
        impact[i] = cur
        cur *= 0.72

    bands_log = np.log1p(bands_arr * 2.2)
    p98 = np.percentile(bands_log, 98, axis=0) + 1e-6
    bands_norm = np.clip(bands_log / p98, 0.0, 1.0)

    for i in range(1, n_frames):
        bands_norm[i] = 0.65 * bands_norm[i] + 0.35 * bands_norm[i - 1]
        bass_norm[i] = 0.60 * bass_norm[i] + 0.40 * bass_norm[i - 1]
        vocal_norm[i] = 0.55 * vocal_norm[i] + 0.45 * vocal_norm[i - 1]

    out_data = {
        "fps": fps,
        "duration": dur,
        "n_frames": n_frames,
        "rms": [round(float(x), 3) for x in rms_norm],
        "db": [round(float(x), 1) for x in db_arr],
        "bass": [round(float(x), 3) for x in bass_norm],
        "vocal": [round(float(x), 3) for x in vocal_norm],
        "impact": [round(float(x), 3) for x in impact],
        "bands": [[round(float(v), 3) for v in row] for row in bands_norm],
        "wave": wave_list,
    }
    out_p = song_dir / "audio_features.json"
    out_p.write_text(json.dumps(out_data), encoding="utf-8")
    print(f"[OK] audio_features.json ({n_frames} frames @ {fps}fps | peaks={int((impact > 0.6).sum())} | waveform+dB OK)")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\Documents\Canal\lyrics-as-code\songs\memory_of_a_melody_mask")
    process_song(target)
