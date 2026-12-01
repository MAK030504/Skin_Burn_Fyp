"""Classification backbones. The saved checkpoint records which one was used.

Every backbone is fine-tuned end to end with a new linear head. Each one also
carries the input normalisation it was pretrained with.
"""

from __future__ import annotations

import torch
import torch.nn as nn

IMAGENET_NORM = ((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
CLIP_NORM = ((0.48145466, 0.4578275, 0.40821073), (0.26862954, 0.26130258, 0.27577711))

BACKBONES = {
    "resnet18": {"kind": "torchvision", "norm": IMAGENET_NORM},
    "efficientnet_b0": {"kind": "torchvision", "norm": IMAGENET_NORM},
    "mobilenet_v3_large": {"kind": "torchvision", "norm": IMAGENET_NORM},
    "convnext_tiny": {"kind": "torchvision", "norm": IMAGENET_NORM},
    "dinov2_vits14": {"kind": "timm", "arch": "vit_small_patch14_dinov2.lvd142m", "norm": IMAGENET_NORM},
    # OpenAI CLIP weights were trained with QuickGELU; the plain ViT-B-32 config would mismatch.
    "clip_vitb32": {"kind": "open_clip", "arch": "ViT-B-32-quickgelu", "pretrained": "openai", "norm": CLIP_NORM},
    "biomedclip": {
        "kind": "open_clip",
        "arch": "hf-hub:microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224",
        "pretrained": None,
        "norm": CLIP_NORM,
    },
}


def backbone_normalization(backbone: str) -> tuple[tuple[float, ...], tuple[float, ...]]:
    return _spec(backbone)["norm"]


def build_model(backbone: str, num_classes: int, pretrained: bool) -> nn.Module:
    spec = _spec(backbone)
    if spec["kind"] == "torchvision":
        return _torchvision(backbone, num_classes, pretrained)
    if spec["kind"] == "timm":
        import timm

        return timm.create_model(spec["arch"], pretrained=pretrained, num_classes=num_classes, img_size=224)
    return _ImageEncoderClassifier(spec, num_classes, pretrained)


def _spec(backbone: str) -> dict:
    if backbone not in BACKBONES:
        raise SystemExit(f"Unknown backbone {backbone!r}. Use one of: {', '.join(BACKBONES)}.")
    return BACKBONES[backbone]


def _torchvision(backbone: str, num_classes: int, pretrained: bool) -> nn.Module:
    import torchvision

    weights = torchvision.models.get_model_weights(backbone).DEFAULT if pretrained else None
    model = torchvision.models.get_model(backbone, weights=weights)
    if backbone == "resnet18":
        model.fc = nn.Linear(model.fc.in_features, num_classes)
    elif backbone == "efficientnet_b0":
        model.classifier[1] = nn.Linear(model.classifier[1].in_features, num_classes)
    elif backbone == "mobilenet_v3_large":
        model.classifier[3] = nn.Linear(model.classifier[3].in_features, num_classes)
    elif backbone == "convnext_tiny":
        model.classifier[2] = nn.Linear(model.classifier[2].in_features, num_classes)
    return model


class _ImageEncoderClassifier(nn.Module):
    """The image tower of a CLIP-style model with a new linear head. The text tower is dropped."""

    def __init__(self, spec: dict, num_classes: int, pretrained: bool) -> None:
        super().__init__()
        import open_clip

        tag = spec.get("pretrained") if pretrained else None
        clip_model = open_clip.create_model(spec["arch"], pretrained=tag)
        self.visual = clip_model.visual
        del clip_model
        with torch.no_grad():
            self.visual.eval()
            dim = self.visual(torch.zeros(1, 3, 224, 224)).shape[-1]
        self.head = nn.Linear(dim, num_classes)

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        return self.head(self.visual(images))
