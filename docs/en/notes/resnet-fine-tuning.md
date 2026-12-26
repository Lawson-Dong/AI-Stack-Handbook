# Fine-tuning ResNet with parameter groups

[English handbook](../../../README.en.md) · [Chinese original](../../../%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%BF%81%E7%A7%BB%E5%AD%A6%E4%B9%A0%E7%AF%87.md)

<!-- source-sha256: 8f2b0b68afdf216c98ef32623b2eb1f51693ed3d73fe5d220999fa6e3ef3e098 -->

## Building a model from the ResNet family

```python
from torch import nn
from torchvision import models


def build_resnet(
    model_name="resnet50",
    output_classes=5,
    pretrained=True,
    freeze_backbone=False
):
    # 1. Define supported ResNet architectures
    model_registry = {
        "resnet18": (
            models.resnet18,
            models.ResNet18_Weights.DEFAULT
        ),
        "resnet34": (
            models.resnet34,
            models.ResNet34_Weights.DEFAULT
        ),
        "resnet50": (
            models.resnet50,
            models.ResNet50_Weights.DEFAULT
        ),
        "resnet101": (
            models.resnet101,
            models.ResNet101_Weights.DEFAULT
        ),
        "resnet152": (
            models.resnet152,
            models.ResNet152_Weights.DEFAULT
        )
    }

    # 2. Validate model name
    if model_name not in model_registry:
        raise ValueError(
            f"Unsupported model: {model_name}. "
            f"Available models: {list(model_registry.keys())}"
        )

    # 3. Retrieve model constructor and weights
    model_builder, default_weights = model_registry[model_name]

    weights = default_weights if pretrained else None

    # 4. Build model
    model = model_builder(weights=weights)

    # 5. Optional backbone freezing
    if freeze_backbone:
        for param in model.parameters():
            param.requires_grad = False

    # 6. Replace classification head
    model.fc = nn.Linear(
        in_features=model.fc.in_features,
        out_features=output_classes
    )

    return model
```

When I fine-tune a model, I usually think of it in two parts, the backbone and the classification head.

The classification head is often a linear layer.

## Different learning rates for the backbone and the head

```python
backbone_params = []
classifier_params = []

for name, parameter in model.named_parameters():

    if name.startswith("fc."):
        classifier_params.append(parameter)
    else:
        backbone_params.append(parameter)


optimizer = torch.optim.AdamW(
    [
        {"params": backbone_params, "lr": 1e-4},
        {"params": classifier_params, "lr": 1e-3}
    ],
    weight_decay=1e-4
)
```
