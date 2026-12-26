# Training and evaluation loops with DataLoader

[English handbook](../../../README.en.md) · [Chinese original](../../../%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E8%AE%AD%E7%BB%83%E7%AF%87.md)

<!-- source-sha256: e64d88388ce172ffd0ea6874b0a09c2c5bf6ae5bc7c0fe378d0c9832ff48210e -->

## Reusable functions for one epoch

I use these functions for computer vision tasks.

```python
import torch

from collections.abc import Callable
from timeit import default_timer as Timer


# ==================================================
# Module 1: Training Step
# ==================================================

def train_step(
    model: torch.nn.Module,
    train_dataloader: torch.utils.data.DataLoader,
    loss_fn: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    accuracy_fn: Callable[[torch.Tensor, torch.Tensor], float],
    device: torch.device,
    mixup_alpha: float = 0.0
) -> tuple[float, float]:

    # Initialize metrics
    train_loss, train_acc = 0.0, 0.0
    total_samples = 0

    # Put the model on the target device
    model.to(device)

    # Set up training mode
    model.train()

    # Loop through every batch
    for X_train, y_train in train_dataloader:

        # Put data on the target device
        X_train = X_train.to(device)
        y_train = y_train.to(device)

        # Get the actual batch size
        batch_size = y_train.size(0)

        # Reset gradients
        optimizer.zero_grad(set_to_none=True)

        # Apply MixUp if enabled
        if mixup_alpha > 0:

            mixed_X, y_a, y_b, lam = mixup_data(
                X_train,
                y_train,
                alpha=mixup_alpha
            )

            # Forward pass
            y_train_pred = model(mixed_X)

            # Calculate MixUp loss
            loss = (
                lam * loss_fn(y_train_pred, y_a)
                + (1 - lam) * loss_fn(y_train_pred, y_b)
            )

            # Get predicted class indices
            predictions = y_train_pred.argmax(dim=1)

            # Calculate weighted accuracy
            batch_acc = (
                lam * accuracy_fn(
                    y_true=y_a,
                    y_pred=predictions
                )
                + (1 - lam) * accuracy_fn(
                    y_true=y_b,
                    y_pred=predictions
                )
            )

        # Standard training
        else:

            # Forward pass
            y_train_pred = model(X_train)

            # Calculate standard loss
            loss = loss_fn(y_train_pred, y_train)

            # Calculate standard accuracy
            batch_acc = accuracy_fn(
                y_true=y_train,
                y_pred=y_train_pred.argmax(dim=1)
            )

        # Backward pass
        loss.backward()

        # Update model parameters
        optimizer.step()

        # Accumulate sample-weighted metrics
        train_loss += loss.item() * batch_size
        train_acc += batch_acc * batch_size

        # Accumulate total samples
        total_samples += batch_size

    # Calculate average loss and accuracy
    train_loss /= total_samples
    train_acc /= total_samples

    # Print training results
    print(
        f"Train loss: {train_loss:.5f} | "
        f"Train accuracy: {train_acc:.2f}%"
    )

    return train_loss, train_acc


# ==================================================
# Module 2: Evaluation Step
# ==================================================

def test_step(
    model: torch.nn.Module,
    test_dataloader: torch.utils.data.DataLoader,
    loss_fn: torch.nn.Module,
    accuracy_fn: Callable[[torch.Tensor, torch.Tensor], float],
    device: torch.device
) -> tuple[float, float]:

    # Initialize metrics
    test_loss, test_acc = 0.0, 0.0
    total_samples = 0

    # Put the model on the target device
    model.to(device)

    # Set up evaluation mode
    model.eval()

    # Disable gradient computation
    with torch.inference_mode():

        # Loop through every batch
        for X_test, y_test in test_dataloader:

            # Put data on the target device
            X_test = X_test.to(device)
            y_test = y_test.to(device)

            # Get the actual batch size
            batch_size = y_test.size(0)

            # Forward pass
            y_test_pred = model(X_test)

            # Calculate loss
            loss = loss_fn(y_test_pred, y_test)

            # Calculate accuracy
            batch_acc = accuracy_fn(
                y_true=y_test,
                y_pred=y_test_pred.argmax(dim=1)
            )

            # Accumulate sample-weighted metrics
            test_loss += loss.item() * batch_size
            test_acc += batch_acc * batch_size

            # Accumulate total samples
            total_samples += batch_size

    # Calculate average loss and accuracy
    test_loss /= total_samples
    test_acc /= total_samples

    # Print evaluation results
    print(
        f"Test loss: {test_loss:.5f} | "
        f"Test accuracy: {test_acc:.2f}%"
    )

    return test_loss, test_acc


# ==================================================
# Module 3: Training Time Measurement
# ==================================================

def print_train_time(
    start: float,
    end: float,
    device: torch.device | None = None
) -> float:

    """
    Calculate and print the total computation time.

    Args:
        start (float): Start time of computation.
        end (float): End time of computation.
        device: Computation device.

    Returns:
        float: Total computation time in seconds.
    """

    # Calculate total computation time
    total_time = end - start

    # Print computation time
    print(
        f"Train time on {device}: "
        f"{total_time:.3f} seconds"
    )

    return total_time
```

## The training loop

```python
import copy
import torch

from collections.abc import Callable
from timeit import default_timer as Timer


# ==================================================
# Module: Model Training Engine
# ==================================================

def train_model(
    model: torch.nn.Module,
    train_dataloader: torch.utils.data.DataLoader,
    test_dataloader: torch.utils.data.DataLoader,
    loss_fn: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    accuracy_fn: Callable[[torch.Tensor, torch.Tensor], float],
    epochs: int,
    device: torch.device,
    scheduler: torch.optim.lr_scheduler.LRScheduler |
               torch.optim.lr_scheduler.ReduceLROnPlateau |
               None = None
) -> tuple[torch.nn.Module, dict]:

    # Validate the number of epochs
    if epochs <= 0:
        raise ValueError("Epochs must be greater than zero.")

    # Initialize best model tracking
    best_acc = float("-inf")
    best_epoch = 0
    best_model_wts = copy.deepcopy(model.state_dict())

    # Initialize training history
    results = {
        "train_loss": [],
        "train_acc": [],
        "val_loss": [],
        "val_acc": [],
        "learning_rates": []
    }

    # Start timer
    start_time = Timer()

    # Loop through every epoch
    for epoch in range(epochs):

        print(f"\nEpoch: {epoch + 1}/{epochs}")
        print("-" * 50)

        # Record current learning rates
        current_lrs = [
            group["lr"]
            for group in optimizer.param_groups
        ]

        results["learning_rates"].append(current_lrs)

        # Training
        train_loss, train_acc = train_step(
            model=model,
            train_dataloader=train_dataloader,
            loss_fn=loss_fn,
            optimizer=optimizer,
            accuracy_fn=accuracy_fn,
            device=device
        )

        # Validation
        val_loss, val_acc = test_step(
            model=model,
            test_dataloader=test_dataloader,
            loss_fn=loss_fn,
            accuracy_fn=accuracy_fn,
            device=device
        )

        # Update learning rate
        if scheduler is not None:

            if isinstance(
                scheduler,
                torch.optim.lr_scheduler.ReduceLROnPlateau
            ):
                scheduler.step(val_loss)

            else:
                scheduler.step()

        # Record training history
        results["train_loss"].append(train_loss)
        results["train_acc"].append(train_acc)
        results["val_loss"].append(val_loss)
        results["val_acc"].append(val_acc)

        # Update the best model
        if val_acc > best_acc:

            best_acc = val_acc
            best_epoch = epoch + 1

            best_model_wts = copy.deepcopy(
                model.state_dict()
            )

            print(
                f"Found new best model! "
                f"Acc: {best_acc:.5f}%"
            )

    # Restore the best model weights
    model.load_state_dict(best_model_wts)

    # End timer
    end_time = Timer()

    # Calculate total training time
    total_time = print_train_time(
        start=start_time,
        end=end_time,
        device=device
    )

    # Record best model information
    results["best_acc"] = best_acc
    results["best_epoch"] = best_epoch
    results["train_time"] = total_time

    # Print final training results
    print(f"\nBest epoch: {best_epoch}")
    print(f"Best validation accuracy: {best_acc:.5f}%")

    return model, results
```

This training loop updates the learning rate and keeps the model weights from the epoch with the highest validation accuracy.
