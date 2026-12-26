# Gradients, GPU memory and weight storage in PyTorch

[English handbook](../../../README.en.md) · [Chinese original](../../../%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E7%AE%97%E6%B3%95%E4%BE%A7AI%20Infra%E7%AF%87.md)

<!-- source-sha256: 75970cc04494acb9f5f5412ce69a0233cf02590893f20ef8b8aed16cb0c0a7c6 -->

## Saving GPU memory

### 1. Accumulating loss with `loss.item()`

When adding up batch losses over an epoch, I use `.item()` to keep the running total from holding on to the computation graph. This can save memory and help the training loop run faster.

In PyTorch, the loss computed from a forward pass is a tensor. When PyTorch tracks gradients, the tensor’s `grad_fn` connects it to the operations that produced it. That is how `loss.backward()` can trace the computation back through the model.

With `train_loss += loss`, the running total becomes a tensor too. Each iteration attaches another batch’s graph to the total. As training goes on, that chain can consume more and more GPU memory and eventually trigger an out-of-memory error (`OOM`).

Calling `loss.item()` extracts the scalar value as a Python number. The running total can then hold a float without retaining the graph.

Here is the pattern I use.

```python
for batch, (X_train, y_train) in enumerate(train_dataloader):

	X_train, y_train = X_train.to(device), y_train.to(device)

    y_train_pred = model(X_train)

    loss = loss_fn(y_train_pred, y_train)
    acc = accuracy_fn(
        y_true=y_train,
        y_pred=y_train_pred.argmax(dim=1)
    )

    optimizer.zero_grad()

    loss.backward()

    optimizer.step()

    train_loss += loss.item()        #  <------------- AT HERE!!!!!!
    train_acc += acc

train_loss /= len(train_dataloader)
train_acc /= len(train_dataloader)

print(f"Train loss: {train_loss:.5f} | Train accuracy: {train_acc:.2f}%")
```



### 2. Clearing gradients with `optimizer.zero_grad(set_to_none=True)`

Where do the gradients live? Each trainable parameter in PyTorch can have a `.grad` attribute that stores the gradient computed by `loss.backward()`.

Consider this example.

```python
import torch

w = torch.tensor([1., 2., 3.], requires_grad=True)

loss = (w ** 2).sum()
loss.backward()

print(loss)
print(w.grad)
```

The output is

```
tensor(14., grad_fn=<SumBackward0>)
tensor([2., 4., 6.])
```

When the computation runs on a GPU, both the model parameters and their corresponding gradient tensors occupy GPU memory.

```mermaid
flowchart TB
    subgraph GPU["GPU Memory"]
        direction TB

        subgraph P["Parameter (w)"]
            direction LR
            W1["1.0"] ~~~ W2["2.0"] ~~~ W3["3.0"]
        end

        subgraph G["Gradient (w.grad)"]
            direction LR
            G1["2.0"] ~~~ G2["4.0"] ~~~ G3["6.0"]
        end

        P ~~~ G
    end

    classDef parameter fill:#e0ecff,stroke:#3b82f6,color:#1e293b;
    classDef gradient fill:#fff0dc,stroke:#d97706,color:#1e293b;

    class W1,W2,W3 parameter;
    class G1,G2,G3 gradient;

    style GPU fill:transparent,stroke:#999999
    style P fill:transparent,stroke:transparent
    style G fill:transparent,stroke:transparent
```

By default, the next call to `loss.backward()` adds the newly computed gradients to the existing ones. When I want an independent update for each batch, I clear the previous gradients with `optimizer.zero_grad()` before backpropagation.

With `optimizer.zero_grad(set_to_none=False)`, PyTorch sets every entry in the gradient tensor to zero. The tensor still occupies memory.

With `optimizer.zero_grad(set_to_none=True)`, `.grad` releases its reference to the gradient tensor. Once no references remain, that memory can be reused.

```mermaid
flowchart TB
    subgraph Original["Original Gradient"]
        direction LR
        G1["2.0"] ~~~ G2["4.0"] ~~~ G3["6.0"]
    end

    Original -->|set_to_none=False| Zero
    Original -->|set_to_none=True| None

    subgraph Zero["False"]
        direction LR
        Z1["0.0"] ~~~ Z2["0.0"] ~~~ Z3["0.0"]
    end

    subgraph None["True"]
        N["None"]
    end

    Zero --> A["Tensor remains allocated<br/>Elements must be zeroed"]
    None --> B["Tensor reference released<br/>No elementwise zeroing"]

    A --> C["GPU memory remains in use"]
    B --> D["GPU memory can be reused"]

    classDef tensor fill:#e0ecff,stroke:#3b82f6,color:#1e293b;
    classDef none fill:#f0f8f3,stroke:#16a34a,stroke-dasharray:5 5,color:#1e293b;
    classDef description fill:transparent,stroke:transparent;
    classDef retained fill:#e0ecff,stroke:transparent,color:#1e293b;
    classDef released fill:#dcfce7,stroke:transparent,color:#1e293b;

    class G1,G2,G3,Z1,Z2,Z3 tensor;
    class N none;
    class A,B description;
    class C retained;
    class D released;

    style Original fill:transparent,stroke:transparent
    style Zero fill:transparent,stroke:transparent
    style None fill:transparent,stroke:transparent
```

What happens on the next backward pass? With `set_to_none=False`, PyTorch accumulates gradients into a tensor of zeros. With `set_to_none=True`, it can store a newly computed gradient in `.grad` directly, avoiding the addition to an all-zero tensor.

The original training-loop sketch is reproduced below. The `set_to_none` option discussed here belongs to `zero_grad`. The sketch shows it on `step`, so check that call before running the example.

```python
for batch, (X_train, y_train) in enumerate(train_dataloader):

	X_train, y_train = X_train.to(device), y_train.to(device)

    y_train_pred = model(X_train)

    loss = loss_fn(y_train_pred, y_train)
    acc = accuracy_fn(
        y_true=y_train,
        y_pred=y_train_pred.argmax(dim=1)
    )

    optimizer.zero_grad()

    loss.backward()

    optimizer.step(set_to_none=False)    #  <------------- AT HERE!!!!!!

    train_loss += loss.item()        
    train_acc += acc

train_loss /= len(train_dataloader)
train_acc /= len(train_dataloader)

print(f"Train loss: {train_loss:.5f} | Train accuracy: {train_acc:.2f}%")
```

---

## How model weights are stored

A deep learning model’s weights are multidimensional arrays, or tensors.

During GPU training, each layer’s weights live in GPU memory. I find it helpful to separate a tensor into two parts.

- **Metadata** describes the shape, data type (`dtype`, such as `float32` or `bfloat16`), strides and device (`cpu` or `cuda:0`).
- **Storage** holds the numbers. For a contiguous row-major matrix with shape `[4096, 4096]` and dtype `bf16`, that is `4096 × 4096 × 2 bytes ≈ 32 MB` of contiguous memory.

After training, `model.state_dict()` returns an ordered dictionary like this one.

```
python
{
  "embed_tokens.weight":            Tensor[32000, 4096],
  "layers.0.self_attn.q_proj.weight": Tensor[4096, 4096],
  "layers.0.mlp.up_proj.weight":     Tensor[11008, 4096],
  ...
  "lm_head.weight":                 Tensor[32000, 4096],
}
```

The values in this dictionary are `torch.Tensor` objects. In the model, trainable parameters are `nn.Parameter` objects. By default, `state_dict()` detaches the values from the computation graph. The dictionary does not describe how to construct the network. To run a forward pass with saved weights, I first build the model in code and then load the corresponding entries by key.

For a quick estimate of the weight file size, I use

**File size ≈ parameter count × bytes per parameter**

The bytes per parameter depend on the `dtype`. Here is my reference table.

| Data type | PyTorch notation | Bits | Bytes | Notes |
| --- | --- | --- | --- | --- |
| float64 / double | `torch.float64` | 64 | 8 | Common in scientific computing, less so in deep learning |
| **float32 / fp32** | `torch.float32` | 32 | 4 | PyTorch’s default floating-point type, also used for master weights and optimizer state |
| tf32 | Compute mode | 19 effective bits | 4 | Internal precision for matrix multiplication on Ampere and newer GPUs. Storage stays in fp32. |
| **bfloat16 / bf16** | `torch.bfloat16` | 16 | 2 | Same exponent range as fp32. Common in large-model training and inference. |
| **float16 / fp16** | `torch.float16` | 16 | 2 | More precision than bf16 but a smaller range, with a greater risk of overflow |
| fp8 (E4M3 / E5M2) | `torch.float8_e4m3fn` and variants | 8 | 1 | Training and inference on GPUs such as the H100 |
| int8 | `torch.int8` | 8 | 1 | Common in quantization |
| uint8 | `torch.uint8` | 8 | 1 | Image pixels and packed low-bit data |
| int4 / nf4 | Packed | 4 | 0.5 | Two values per byte, used in GPTQ, AWQ and QLoRA |
| fp4 (MXFP4 / NVFP4) | Packed | 4 | 0.5 | Supported on Blackwell GPUs |
| int64 / long | `torch.int64` | 64 | 8 | Default type for indices and token IDs |
| int32               | `torch.int32`           | 32     | 4   |                                          |
| int16               | `torch.int16`           | 16     | 2   |                                          |
| bool | `torch.bool` | 8 | 1 | Each Boolean occupies a full byte |
| complex64 | `torch.complex64` | 64 | 8 | One fp32 value each for the real and imaginary parts |

### Where the weights live after initialization

After `model = Model()`, the model object holds the weights in a **tree of modules**.

Take this example. The original sketch uses `nn.Liner` and omits `self` in the constructor signature. Read it as a sketch of the module structure.

```python
class Model(nn.Module):
	def __init__():
		super().__init__()
		self.fc1 = nn.Liner(4,8)
		self.block = nn.Sequential(
			nn.ReLU(),
			nn.Linear(8,2)
		)
		self.bn = nn.BatchNorm1d(8)
		
model = Model()
```

After initialization, the object looks roughly like this.

```
model (Model)
├── _parameters: {}                      ← No parameters defined directly on Model
├── _modules:
│   ├── "fc1"  → Linear
│   │     └── _parameters: {"weight": Parameter[8,4], "bias": Parameter[8]}
│   ├── "block" → Sequential
│   │     └── _modules:
│   │          ├── "0" → ReLU    (no parameters)
│   │          └── "1" → Linear
│   │               └── _parameters: {"weight": Parameter[2,8], "bias": Parameter[2]}
│   └── "bn" → BatchNorm1d
│         ├── _parameters: {"weight": [8], "bias": [8]}       ← trainable
│         └── _buffers: {"running_mean": [8], "running_var": [8], "num_batches_tracked": []}  ← saved without training
```

A parameter is a tensor. `nn.Parameter` subclasses `torch.Tensor` and defaults to `requires_grad=True`. Each tensor points to underlying storage, a contiguous block of one-dimensional memory. In the usual default setup, initialization allocates that memory on the CPU in `float32`. To train on a GPU, I call `model.to(device)`.

If I think of a model as its architecture plus its weights, the architecture itself takes memory too. Much of that memory belongs to Python objects.

For the `model = Model()` example above, the **architecture** includes several kinds of objects.

- **Module instances.** Each `nn.Linear` or `nn.ReLU` instance is a Python object with dictionaries for `_parameters`, `_modules`, `_buffers`, hooks and other state.
- **Hyperparameters and attributes.** Values such as `in_features=4096`, `eps=1e-5` and `training=True` are ordinary Python integers, floats and Booleans.
- **Class code.** Instances share the compiled bytecode for methods such as `forward`.
- **Tensor metadata.** Each parameter has a Python wrapper that records its `shape`, `stride`, `dtype` and `device` and points to its storage. The overhead is on the order of hundreds of bytes per wrapper.

When I move the model to a GPU, the module objects, dictionaries and tensor metadata stay in CPU memory. `model.to(device)` moves tensor data into GPU memory, and the storage pointers then refer to GPU addresses.

### Building the architecture without allocating the weights

PyTorch’s [`meta` device](https://docs.pytorch.org/docs/2.15/meta.html) is a virtual device. Tensors on it record shape and type without allocating storage for the values. Here is a small experiment.

```python
import torch
import torch.nn as nn

with torch.device("meta"):
	model = nn.Sequential(*[nn.Linear(4096, 4096) for _ in range(32)])
	
print(model[0].weight)
```

The output looks like this.

```
Parameter containing:
tensor(..., device='meta', size=(4096, 4096), requires_grad=True)
```

For operations on meta tensors, PyTorch can infer the shape of the result without computing its numerical values.

```python
a = torch.empty(32, 4096, device="meta")
w = torch.empty(4096, 11008, device="meta")
y = a @ w
print(y)
```

The result is

```
torch.Size([32, 11008])
tensor(..., device='meta', size=(32, 11008))
```

Hugging Face uses this trick when loading large models. It builds an empty model on the meta device and loads the weights one at a time, avoiding a full round of random initialization that would immediately be overwritten.

Distributed training can use the same idea to allocate memory on demand. With systems such as FSDP and TorchTitan, the model can be built on the meta device first. Each GPU then allocates storage for its own share of the parameters, so every GPU need not load the full set of weights.
