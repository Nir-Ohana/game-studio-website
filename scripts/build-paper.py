"""The site's paper, cut from the same Krea 2 sheets as Shelly Jigsaw's (Nir-Ohana/puzzle-game#1174).

    python -I -B scripts/build-paper.py C:/dev/puzzle-game

Writes public/images/paper/: two tiles that repeat without a seam (the cream
page and the deep teal sea floor) and three paper waves, each WAVE px wide and
repeating sideways, so CSS can drift them. A wave carries its cut edge and the
soft shadow it drops on the paper behind it.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(__file__).resolve().parents[1] / "public" / "images" / "paper"
TILE = 384
WAVE = 1600
HEIGHT = 170
SS = 4

PAGE = (240, 228, 210)
AQUA = (157, 206, 200)
TEAL = (52, 150, 149)
DEEP = (23, 81, 98)  # --deep in src/styles/global.css, the studio logo's own paper
SHADOW = (12, 44, 52)


def seamless(patch: np.ndarray) -> np.ndarray:
    """Moisan's periodic component: the patch without the jump its edges would show when tiled."""
    m, n = patch.shape
    v = np.zeros_like(patch)
    v[0] += patch[-1] - patch[0]
    v[-1] += patch[0] - patch[-1]
    v[:, 0] += patch[:, -1] - patch[:, 0]
    v[:, -1] += patch[:, 0] - patch[:, -1]
    den = 2 * np.cos(2 * np.pi * np.arange(m) / m)[:, None] + 2 * np.cos(2 * np.pi * np.arange(n) / n)[None] - 4
    den[0, 0] = 1
    smooth = np.fft.fft2(v) / den
    smooth[0, 0] = 0
    return patch - np.real(np.fft.ifft2(smooth))


def grain(sheet: Path, width: int, height: int) -> np.ndarray:
    """A sheet's fibres without its colour or light: zero mean, about -2 to 2."""
    grey = np.asarray(Image.open(sheet).convert("L"), np.float64)
    fibre = (grey - ndimage.gaussian_filter(grey, 16))[48:-48, 48:-48]
    fibre = np.tanh(fibre / (np.percentile(np.abs(fibre), 90) + 1e-6) / 2) * 2
    return seamless(fibre[:height, :width])


def paper(colour: tuple, fibre: np.ndarray, strength: float) -> np.ndarray:
    return np.asarray(colour, np.float64) + fibre[..., None] * strength


def save(name: str, rgb: np.ndarray, alpha: np.ndarray | None = None) -> None:
    planes = rgb if alpha is None else np.dstack([rgb, alpha * 255])
    path = OUT / f"{name}.webp"
    Image.fromarray(np.clip(planes, 0, 255).round().astype(np.uint8)).save(path, quality=90, alpha_quality=100, method=6)
    print(path.name, planes.shape[1], "x", planes.shape[0], path.stat().st_size // 1024, "KB")


def wave(name: str, colour: tuple, fibre: np.ndarray, phase: float) -> None:
    """Two whole sine periods, so the right edge meets the left."""
    x = np.arange(WAVE * SS) / SS
    turn = 2 * math.pi * x / WAVE
    top = 62 + 26 * np.sin(2 * turn + phase) + 9 * np.sin(3 * turn + 2 * phase)
    y = np.arange(HEIGHT * SS)[:, None] / SS
    mask = (y >= top[None]).astype(np.float64).reshape(HEIGHT, SS, WAVE, SS).mean(axis=(1, 3))
    blur = lambda m, s: ndimage.gaussian_filter(m, s, mode=("nearest", "wrap"))
    shadow = np.maximum(blur(mask, 9) * 0.42, blur(mask, 2.5) * 0.3) * (1 - mask)
    shadow *= np.clip(np.arange(HEIGHT) / 14, 0, 1)[:, None]
    lit = np.clip(mask - np.roll(mask, 2, axis=0) * (np.arange(HEIGHT) >= 2)[:, None], 0, 1)
    face = paper(colour, np.tile(fibre, (1, WAVE // fibre.shape[1])), 6.0) + lit[..., None] * np.array([26, 46, 48])
    alpha = mask + shadow
    share = (mask / np.maximum(alpha, 1e-6))[..., None]
    save(name, face * share + np.asarray(SHADOW, np.float64) * (1 - share), alpha)


def main() -> None:
    sheets = Path(sys.argv[1]) / "design" / "mockups" / "paper-1173" / "materials"
    OUT.mkdir(parents=True, exist_ok=True)
    save("page", paper(PAGE, grain(sheets / "tex_fibre.jpg", TILE, TILE), 3.6))
    save("deep", paper(DEEP, grain(sheets / "tex_teal.jpg", TILE, TILE), 6.0))
    strip = grain(sheets / "tex_teal.jpg", WAVE // 4, HEIGHT)
    wave("wave-back", AQUA, strip, 0.6)
    wave("wave-middle", TEAL, strip, 2.4)
    wave("wave-front", DEEP, strip, 4.3)


main()
