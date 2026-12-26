# Dropout in PyTorch

[English handbook](../../../README.en.md) · [Chinese original](../../../%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E4%B8%8D%E5%90%8C%E7%9A%84layer.md)

<!-- source-sha256: 2bd4ed0e8870a35d7230a78a16c4711e609fa818963f254f08f09c0913a4e45c -->

## What does `nn.Dropout()` do?

I use dropout primarily to reduce overfitting. Before deciding where to put it, it helps to understand what it does to a tensor and how PyTorch’s dropout layers differ.

During training, `nn.Dropout(p=0.5)` independently sets each input element to zero with probability 0.5. Each surviving value is scaled by `1/(1-p)=2` before it goes to the next layer. Half the values drop out on average. The exact count varies, and the mask can change from one forward pass to the next.

Dropout acts on tensor values. The architecture, channels and output dimensions stay in place. Only the values passed on to the next layer change.

These are the two variants I use most often.

| Property | [**nn.Dropout**](https://docs.pytorch.org/docs/2.15/generated/torch.nn.modules.dropout.Dropout.html) | [**nn.Dropout2d**](https://docs.pytorch.org/docs/2.15/generated/torch.nn.Dropout2d.html) |
| --- | --- | --- |
| What gets dropped | Individual activation values | Entire 2D channels (feature maps) |
| Example input shape | `(N, features)` | `(N, C, H, W)` |
| Typical pairing | Fully connected layer, `nn.Linear` | 2D convolution, `nn.Conv2d` |
| Purpose | Regularize fully connected layers | Encourage less dependence between feature maps in image models |

In this classifier I put `nn.Dropout()` after `Flatten()` and before `Linear()`.

```
Flatten → Dropout → Linear
```

Here is the corresponding implementation.

```python
self.classifier = nn.Sequential(
        nn.Flatten(),
        nn.Dropout(p=0.5),
        nn.Linear(
            in_features=hidden_units*7*7,
            out_features=output_shape
        )
    )
```


At this point, the linear layer can have so many parameters that it starts to memorize the training set. Randomly cutting off about half of its input features (`p=0.5`) makes it harder to rely on a handful of cues. The classifier has to work with different combinations of the features that survive.

At inference time I want the full set of features. Calling `model.eval()` switches dropout off. Calling `model.train()` switches random masking and rescaling back on.
