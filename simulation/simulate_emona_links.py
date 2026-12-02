import argparse
import os, json
import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt, resample_poly

MANIFEST = "data/master/master_manifest.json"
OUT_ROOT = "simulation/outputs"
SR = 24000
rng = np.random.default_rng(42)
fsk_rng = np.random.default_rng(1016)

def lowpass(x, cutoff_hz, sr=SR, order=5):
    b, a = butter(order, cutoff_hz / (0.5 * sr), btype="low")
    return filtfilt(b, a, x)

def add_awgn(x, snr_db):
    sig_power = np.mean(x ** 2) + 1e-12
    noise_power = sig_power / (10 ** (snr_db / 10.0))
    return x + rng.normal(0, np.sqrt(noise_power), size=x.shape)

def sim_am(x, mod_index=0.7, snr_db=22.0):
    # Envelope detector recovers |1 + m * x(t)| - DC
    env = np.abs(1.0 + mod_index * x)
    demod = env - np.mean(env)
    demod = add_awgn(demod, snr_db)
    return lowpass(demod, 4200)

def sim_dsbsc(x, phase_deg=60.0, snr_db=20.0):
    # Coherent detection scales signal by cos(delta_phi) while noise stays constant
    attenuation = np.cos(np.deg2rad(phase_deg))
    demod = add_awgn(attenuation * x, snr_db)
    return lowpass(demod, 4200)

def sim_fm(x, freq_dev_hz=3500.0, snr_db=28.0):
    # Baseband FM deviation + high-SNR FM capture improvement + 4.5 kHz audio LPF
    phase = 2 * np.pi * freq_dev_hz * np.cumsum(x) / SR
    inst_freq = np.diff(np.unwrap(phase), prepend=phase[0]) * SR / (2 * np.pi * freq_dev_hz)
    demod = add_awgn(inst_freq, snr_db)
    return lowpass(demod, 4500)

def sim_qpsk_cliff(x, bit_error_rate=0.015):
    # 8-bit uniform PCM quantization + random bit flips near digital cliff
    q = np.clip(np.round((x + 1.0) * 127.5), 0, 255).astype(np.uint8)
    bits = np.unpackbits(q)
    flips = rng.random(bits.shape) < bit_error_rate
    corrupted_bits = np.bitwise_xor(bits, flips.astype(np.uint8))
    q_rx = np.packbits(corrupted_bits).astype(np.float32)
    demod = (q_rx / 127.5) - 1.0
    return lowpass(demod, 4000)

def sim_fsk_bfsk(x, snr_db=3.5):
    # 8 kHz 8-bit uniform PCM -> orthogonal BFSK keying -> AWGN -> non-coherent envelope detection
    x_8k = np.clip(resample_poly(x, 1, 3), -1.0, 1.0)
    q = np.clip(np.round((x_8k + 1.0) * 127.5), 0, 255).astype(np.uint8)
    bits = np.unpackbits(q)

    sps = 8
    t = np.arange(sps, dtype=np.float32)
    tone0 = np.cos(2.0 * np.pi * 1.0 * t / sps)
    tone1 = np.cos(2.0 * np.pi * 2.0 * t / sps)
    sin0 = np.sin(2.0 * np.pi * 1.0 * t / sps)
    sin1 = np.sin(2.0 * np.pi * 2.0 * t / sps)

    tx = np.where(bits[:, None] == 1, tone1[None, :], tone0[None, :])
    sig_power = float(np.mean(tx ** 2)) + 1e-12
    noise_std = np.sqrt(sig_power / (10.0 ** (snr_db / 10.0)))
    rx = tx + fsk_rng.normal(0.0, noise_std, size=tx.shape).astype(np.float32)

    e0 = (rx @ tone0) ** 2 + (rx @ sin0) ** 2
    e1 = (rx @ tone1) ** 2 + (rx @ sin1) ** 2
    rx_bits = (e1 > e0).astype(np.uint8)

    q_rx = np.packbits(rx_bits).astype(np.float32)
    y_8k = (q_rx / 127.5) - 1.0
    y_24k = resample_poly(y_8k, 3, 1)
    if len(y_24k) < len(x):
        y_24k = np.pad(y_24k, (0, len(x) - len(y_24k)))
    else:
        y_24k = y_24k[:len(x)]
    return lowpass(y_24k.astype(np.float32), 3800)

def main():
    parser = argparse.ArgumentParser(description="Generate pre-flight software modulation simulations.")
    parser.add_argument("--manifest", default=MANIFEST)
    parser.add_argument("--out-root", default=OUT_ROOT)
    parser.add_argument("--only", nargs="*", help="Optional subset of condition names to generate.")
    args = parser.parse_args()

    with open(args.manifest) as f:
        data = json.load(f)
    clips = data["clips"] if isinstance(data, dict) and "clips" in data else data

    conditions = {
        "sim_am_normal": lambda x: sim_am(x, mod_index=0.7, snr_db=22.0),
        "sim_am_overmod": lambda x: sim_am(x, mod_index=1.35, snr_db=20.0),
        "sim_dsbsc_phase60": lambda x: sim_dsbsc(x, phase_deg=60.0, snr_db=18.0),
        "sim_fm_nbfm": lambda x: sim_fm(x, freq_dev_hz=3500.0, snr_db=28.0),
        "sim_qpsk_cliff": lambda x: sim_qpsk_cliff(x, bit_error_rate=0.015),
        "sim_fsk_bfsk": lambda x: sim_fsk_bfsk(x, snr_db=3.5),
    }

    selected = args.only if args.only else list(conditions.keys())
    for cond_name in selected:
        if cond_name not in conditions:
            raise ValueError(f"Unknown condition: {cond_name}")
        fn = conditions[cond_name]
        cond_dir = os.path.join(args.out_root, cond_name)
        os.makedirs(cond_dir, exist_ok=True)
        for item in clips:
            y, sr = sf.read(item["clean_path"], dtype="float32")
            if sr != SR:
                raise ValueError(f"Expected {SR} Hz audio, got {sr} Hz for {item['clean_path']}")
            if y.ndim != 1:
                raise ValueError(f"Expected mono audio, got shape {y.shape} for {item['clean_path']}")
            y = y / max(np.abs(y).max(), 1e-6)
            y_sim = fn(y)
            y_sim = (y_sim / max(np.abs(y_sim).max(), 1e-6)) * 0.85
            sf.write(os.path.join(cond_dir, f"{item['id']}.wav"), y_sim.astype(np.float32), sr)
        print(f"Generated {len(clips)} synthetic clips for {cond_name} -> {cond_dir}/")


if __name__ == "__main__":
    main()
