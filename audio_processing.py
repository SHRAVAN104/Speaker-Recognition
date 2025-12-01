import numpy as np
import librosa
from scipy.fftpack import dct

# constants
SR = 16000
N_MFCC = 13
N_FFT = 512
HOP = 160
WIN = 400


def extract_mfcc_mean(y, sr=SR, n_mfcc=N_MFCC, n_fft=N_FFT, hop_length=HOP, win_length=WIN):
    mf = librosa.feature.mfcc(
        y=y,
        sr=sr,
        n_mfcc=n_mfcc,
        n_fft=n_fft,
        hop_length=hop_length,
        win_length=win_length
    )
    return np.mean(mf, axis=1)


def extract_ifcc_mean(y, sr=SR, n_mfcc=N_MFCC, n_fft=N_FFT, hop_length=HOP, win_length=WIN):
    S = np.abs(librosa.stft(
        y,
        n_fft=n_fft,
        hop_length=hop_length,
        win_length=win_length
    )) ** 2

    mel_fb = librosa.filters.mel(sr=sr, n_fft=n_fft, n_mels=n_mfcc)
    inv_mel_fb = mel_fb[::-1, :]

    mel_spec_inv = np.dot(inv_mel_fb, S)
    mel_spec_inv = np.where(mel_spec_inv == 0, 1e-10, mel_spec_inv)

    log_mel = np.log(mel_spec_inv)

    cep = dct(log_mel, axis=0, type=2, norm='ortho')[:n_mfcc]

    return np.mean(cep, axis=1)


def extract_features_for_file(path):
    y, sr = librosa.load(path, sr=SR, mono=True)

    # trim silence
    try:
        yt, _ = librosa.effects.trim(y, top_db=30)
        if len(yt) < WIN:
            yt = y
    except:
        yt = y

    mf_mean = extract_mfcc_mean(yt, sr)
    ifc_mean = extract_ifcc_mean(yt, sr)

    return np.concatenate([mf_mean, ifc_mean])
