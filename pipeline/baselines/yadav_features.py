"""Image features following Yadav et al. (2019), IEEE JTEHM.

The paper resizes the image, converts it to CIELAB, and trains an SVM on
{HoG, Hue, Chroma, Kurtosis, Skewness}, with the variance of the a* channel called
out as the most useful colour feature. It does not give the image size, the HoG
parameters, or the exact statistics. The choices below fill those gaps and are
listed in the results note as deviations.
"""

from __future__ import annotations

import numpy as np
from PIL import Image
from scipy.stats import kurtosis, skew
from skimage.color import rgb2lab
from skimage.feature import hog

COLOR_FEATURE_NAMES = [
    "L_mean", "a_mean", "b_mean",
    "L_var", "a_var", "b_var",
    "hue_circular_mean_deg", "hue_circular_std_deg",
    "chroma_mean", "chroma_var",
    "L_skew", "a_skew", "b_skew",
    "L_kurtosis", "a_kurtosis", "b_kurtosis",
]


def load_rgb(path: str, size: int) -> np.ndarray:
    """Read an image as RGB floats in [0, 1], resized to size x size."""
    with Image.open(path) as image:
        rgb = image.convert("RGB").resize((size, size), Image.BILINEAR)
    return np.asarray(rgb, dtype=np.float64) / 255.0


def color_features(lab: np.ndarray) -> np.ndarray:
    """Hue, chroma, and the first four moments of the L*, a*, b* channels."""
    channels = [lab[..., index].ravel() for index in range(3)]
    a_star, b_star = channels[1], channels[2]

    hue = np.arctan2(b_star, a_star)
    mean_sin, mean_cos = np.sin(hue).mean(), np.cos(hue).mean()
    resultant = min(np.hypot(mean_sin, mean_cos), 1.0)
    hue_mean = np.degrees(np.arctan2(mean_sin, mean_cos))
    hue_std = np.degrees(np.sqrt(-2.0 * np.log(max(resultant, 1e-12))))

    chroma = np.hypot(a_star, b_star)

    values = (
        [channel.mean() for channel in channels]
        + [channel.var() for channel in channels]
        + [hue_mean, hue_std, chroma.mean(), chroma.var()]
        + [skew(channel) for channel in channels]
        + [kurtosis(channel) for channel in channels]
    )
    return np.nan_to_num(np.asarray(values, dtype=np.float64))


def hog_features(lab: np.ndarray, hog_cfg: dict) -> np.ndarray:
    """HoG on the lightness channel."""
    lightness = lab[..., 0] / 100.0
    return hog(
        lightness,
        orientations=int(hog_cfg["orientations"]),
        pixels_per_cell=(int(hog_cfg["pixels_per_cell"]),) * 2,
        cells_per_block=(int(hog_cfg["cells_per_block"]),) * 2,
        block_norm="L2-Hys",
        feature_vector=True,
    )


def extract(path: str, cfg: dict) -> dict[str, np.ndarray]:
    """Return each feature group for one image so groups can be combined or ablated."""
    lab = rgb2lab(load_rgb(path, int(cfg["image"]["size"])))
    groups = {"color": color_features(lab), "hog": hog_features(lab, cfg["features"]["hog"])}
    for name, hog_cfg in cfg["features"].get("hog_variants", {}).items():
        groups[f"hog_{name}"] = hog_features(lab, hog_cfg)
    return groups
