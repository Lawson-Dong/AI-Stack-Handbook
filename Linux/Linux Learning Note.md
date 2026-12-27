
Research Workflow

*(Local illustration omitted.)*

# Basic Knowledge

## Platform and Envrionment

WSL 2(Windows Subsystem for Linux 2)
[Windows Subsystem for Linux | Microsoft Developer](https://developer.microsoft.com/zh-cn/windows/wsl)
A Microsoft technology that uses lightweight virtualization to run a real Linux kernel and Linux environment directly within Windows, without requiring a dual-boot setup

Environment:

1.Ubuntu
[Get Ubuntu | Download | Ubuntu](https://ubuntu.com/download)
An opensource operation system based on Linux
Suitable for Python/PyTorch/Scientific Research Computing

2.Docker
[Docker](https://github.com/docker)
[Docker | Secure Sandboxes for AI Agents](https://www.docker.com/)
Docker is a containerization platform that enables developers to build, deploy, and run applications in isolated, portable, and reproducible environments called containers.

relationships:
```
Windows
   │
   └── WSL 2
        ├── Ubuntu
        │    └── Linux Development Environment
        │
        └── Docker Desktop Backend
             └── Containers
                  ├── Python Environment
                  ├── PyTorch Environment
                  └── Other Applications
```

classical workflow:
*(Local illustration omitted.)*

```
pwd: Print Working Directory
ls: List 
cd: Change Directory
```

## Linux Home Directory
Linux Home Directory is a user's personal directory in the Linux file system, used to store files, projects, and user-specific configurations.
*(Local illustration omitted.)*


## APT

APT (Advanced Package Tool) is a package management tool used to install, update, upgrade, and remove software packages on Debian-based Linux distributions such as Ubuntu.*(Local illustration omitted.)*

### Python Virtual Environment Tool

A Python virtual environment tool (such as `venv`) creates isolated Python environments for individual projects, allowing them to manage dependencies independently and avoid package version conflicts.

*(Local illustration omitted.)*



# Setting Up the Environment on Windows

**Workflow:** Windows CMD → WSL 2 → Ubuntu → APT → Python Virtual Environment → PyTorch

## 1. Overview

Our goal is to establish a local Linux-based development environment for machine learning and scientific computing without replacing Windows.

|Component|Description|
|---|---|
|Windows CMD|Command-line interface used to launch WSL|
|WSL 2|Runs a real Linux kernel using lightweight virtualization|
|Ubuntu|Linux distribution providing the development environment|
|APT|Package manager for installing and updating system software|
|Python|Programming language used for machine learning|
|venv|Creates isolated Python environments|
|pip|Installs Python packages|
|PyTorch|Deep learning framework for tensor computation and automatic differentiation|
|Docker|Optional containerization platform for reproducible environments|

## 2. Installing WSL 2 and Ubuntu

### Step 1 — Check WSL

Open Windows CMD or PowerShell:

```
wsl --list --verbose
```

Initially, our system displayed:

```
NAME              STATE       VERSION
* docker-desktop   Stopped     2
```

This indicated that Docker Desktop had already created a WSL 2 distribution, but Ubuntu was not yet installed.

### Step 2 — Install Ubuntu

Run:

```
wsl --install -d Ubuntu
```

The installer downloads Ubuntu, registers the distribution, and initializes the Linux environment.

During the first launch, Ubuntu asks you to create a Unix username and password.

**Important:** Linux does not display characters or asterisks when entering passwords. This is normal.

### Step 3 — Verify Installation

From Windows CMD or PowerShell:

```
wsl -l -v
```

Our system subsequently showed:

```
NAME              STATE       VERSION
* docker-desktop   Stopped     2
  Ubuntu           Running     2
```

The `VERSION 2` field confirms that Ubuntu uses WSL 2.

Set Ubuntu as the default distribution:

```
wsl --set-default Ubuntu
```

Launch Ubuntu:

```
wsl -d Ubuntu
```

## 3. Understanding the Linux Terminal

After launching Ubuntu, our terminal prompt looked like:

```
user@workstation:~$
```

The components mean:

- `user` is the example Linux username.
- `workstation` is the example hostname.
- `~`: Current user's home directory.
- `$`: Regular-user shell prompt.

Useful Linux commands:

|Command|Meaning|Purpose|
|---|---|---|
|`pwd`|Print Working Directory|Display current directory|
|`ls`|List|List files and folders|
|`cd`|Change Directory|Navigate directories|
|`mkdir`|Make Directory|Create a directory|
|`touch`|Touch|Create an empty file or update timestamps|
|`cat`|Concatenate|Display or combine file contents|
|`sudo`|Superuser Do|Execute commands with elevated privileges|

Return to the Linux home directory:

```
cd ~
pwd
```

Expected result:

```
/home/user
```

**Note:** Windows drives are accessible inside WSL through paths such as `/mnt/c/`.

## 4. Installing System Development Tools with APT

APT (Advanced Package Tool) is a package management tool used to install, update, upgrade, and remove software packages on Debian-based Linux distributions.

Refresh package information:

```
sudo apt update
```

Upgrade installed packages:

```
sudo apt upgrade -y
```

Install development tools:

```
sudo apt install -y git python3 python3-pip python3-venv
```

Verify installation:

```
python3 --version
git --version
```

**APT vs pip:**

- APT manages system-level software packages.
- pip manages Python packages, preferably inside virtual environments.
    

## 5. Creating the Research Project

We created a dedicated project directory inside Ubuntu:

```
cd ~
mkdir -p research/first-neural-network
cd research/first-neural-network
```

Verify the location:

```
pwd
```

Expected result:

```
/home/user/research/first-neural-network
```

This directory stores our Python code, virtual environment, and training results.

## 6. Creating a Python Virtual Environment

A Python virtual environment isolates dependencies for a specific project.

Create the environment:

```
python3 -m venv .venv
```

Activate it:

```
source .venv/bin/activate
```

The terminal prompt changes to:

```
(.venv) user@workstation:~/research/first-neural-network$
```

The `(.venv)` prefix indicates that the virtual environment is active.

To deactivate it later:

```
deactivate
```

The environment remains on disk even after closing the terminal.

## 7. Installing PyTorch

With the virtual environment activated:

```
python -m pip install torch
```

Check the installed version:

```
python -c "import torch; print(torch.__version__)"
```

Test tensor computation:

```
python -c "import torch; print(torch.rand(2, 2))"
```

Our test successfully generated a random 2×2 tensor, confirming that PyTorch could perform basic tensor operations.

However, we also encountered:

```
UserWarning: Failed to initialize NumPy
No module named 'numpy'
```

Install the missing dependency:

```
python -m pip install numpy
```

Verify both libraries:

```
python -c "import torch, numpy; print('PyTorch:', torch.__version__); print('NumPy:', numpy.__version__)"
```

For this initial experiment, CPU-based training is sufficient. GPU acceleration can be configured separately.

## 8. Creating and Running Python Files

Create a Python file:

```
touch train.py
```

Or open it for editing:

```
nano train.py
```

Run the Python program:

```
python train.py
```

We initially attempted:

```
torch train.py
```

This failed because **PyTorch is a Python library, not a command-line interpreter**.

The correct workflow is:

```
Linux Terminal
      ↓
Python Interpreter
      ↓
train.py
      ↓
PyTorch Library
      ↓
Neural Network Computation
```

## 9. Troubleshooting

### Problem A — `wsl -l -v` fails inside Ubuntu

We received an error from an unrelated Linux program named `wsl`.

Reason: `wsl` without `.exe` inside Ubuntu resolved to a different executable.

Solution:

```
wsl.exe -l -v
```

Alternatively, return to Windows:

```
exit
```

Then run:

```
wsl -l -v
```

### Problem B — Closing CMD accidentally

Closing the terminal does not delete Ubuntu, project files, or installed dependencies.

Reopen CMD:

```
wsl -d Ubuntu
```

Return to the project:

```
cd ~/research/first-neural-network
```

Reactivate the environment:

```
source .venv/bin/activate
```

An active foreground training process may terminate when its terminal closes, but files already saved to disk remain available.

### Problem C — Docker Desktop shows `Stopped`

Docker does not need to run for ordinary Ubuntu, Python, or PyTorch development.

Docker Desktop is only required when using its container engine to build or run containers.

### Problem D — Terminal split into two panes

Windows Terminal supports multiple panes.

To close the unwanted pane, select it and use:

```
Ctrl + Shift + W
```

Alternatively, enter `exit` in that pane.

## 10. Final Environment Architecture

```
Windows
│
├── CMD / PowerShell
│
└── WSL 2
    │
    └── Ubuntu
        │
        ├── APT
        │   ├── Python 3
        │   ├── Git
        │   └── python3-venv
        │
        └── Research Project
            │
            ├── .venv/
            │   ├── Python
            │   ├── pip
            │   ├── PyTorch
            │   └── NumPy
            │
            ├── train.py
            │
            └── Training Results
```

## 11. Quick Start for Future Sessions

Once the environment has been installed, we do not need to repeat the installation process.

**Windows CMD:**

```
wsl -d Ubuntu
```

**Ubuntu:**

```
cd ~/research/first-neural-network
source .venv/bin/activate
python train.py
```

These commands restore the project environment and execute the training script, provided `train.py` contains executable training code.

## 12. Key Takeaways

1. WSL 2 provides the infrastructure to run Linux on Windows.
2. Ubuntu provides the Linux operating environment.
3. APT manages system software packages.
4. Python virtual environments isolate project dependencies.
5. pip installs Python libraries such as PyTorch and NumPy.
6. PyTorch performs tensor computations and supports neural network training.
7. Docker is optional and can improve environment portability and reproducibility.
8. Closing the terminal does not erase installed software or saved project files.
    

**Current progress:** Ubuntu installed, WSL 2 verified, Python virtual environment activated, and PyTorch tensor computation successfully tested.

**Next milestone:** Implement and train the first neural network, evaluate its predictions, and save its learned parameters.

# Train a Deep Neural Network from Zero

*(Local illustration omitted.)*

## 1. Launch Ubuntu from Windows CMD

Press `Win + R`, type `cmd`, and press Enter.

Check WSL:

```
wsl -l -v
```

Launch Ubuntu:

```
wsl -d Ubuntu
```

Navigate to the home directory:

```
cd ~
```

## 2. Create a Research Project

```
mkdir -p research/first-neural-network
cd research/first-neural-network
pwd
```

Expected path:

```
/home/user/research/first-neural-network
```

## 3. Set Up Python

Check Python:

```
python3 --version
```

Install the required tools:

```
sudo apt update
sudo apt install -y python3-venv python3-pip
```

Create a virtual environment:

```
python3 -m venv .venv
```

Activate it:

```
source .venv/bin/activate
```

Your terminal should now display:

```
(.venv) user@workstation:~/research/first-neural-network$
```

## 4. Install and Verify PyTorch

Install PyTorch and NumPy:

```
python -m pip install torch numpy
```

Check the PyTorch version:

```
python -c "import torch; print(torch.__version__)"
```

Test tensor computation:

```
python -c "import torch; print(torch.rand(2, 2))"
```

A randomly generated tensor confirms that PyTorch is working.

## 5. Create the Training Script

Open the Nano text editor:

```
nano train.py
```

Paste the following code:

```
import torch
import torch.nn as nn

torch.manual_seed(42)

# 1. Training data
X = torch.tensor([
    [0., 0.],
    [0., 1.],
    [1., 0.],
    [1., 1.]
])

y = torch.tensor([[0.], [1.], [1.], [0.]])

# 2. Define the neural network
model = nn.Sequential(
    nn.Linear(2, 4),
    nn.Tanh(),
    nn.Linear(4, 1)
)

# 3. Loss function and optimizer
criterion = nn.BCEWithLogitsLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.05)

# 4. Training loop
for epoch in range(2001):
    optimizer.zero_grad()

    logits = model(X)
    loss = criterion(logits, y)

    loss.backward()
    optimizer.step()

    if epoch % 200 == 0:
        print(f"Epoch {epoch}, Loss: {loss.item():.6f}")

# 5. Evaluate the model
with torch.no_grad():
    predictions = torch.sigmoid(model(X))
    print("\nPredictions:")
    print(predictions)

# 6. Save trained weights
torch.save(model.state_dict(), "xor_model.pth")
```

Save the script:

1. Press `Ctrl + O`.
2. Press `Enter`.
3. Press `Ctrl + X`.

## 6. Execute the Training

Run:

```
python train.py
```

The terminal will display training progress:

```
Epoch 0, Loss: ...
Epoch 200, Loss: ...
Epoch 400, Loss: ...
...
Epoch 2000, Loss: ...

Predictions:
tensor(...)
```



Check that the loss decreases and the predictions are close to the expected XOR outputs.

## 7. Check the Saved Model

List the project files:

```
ls -lh
```

Expected files:

```
train.py
xor_model.pth
```

The `.pth` file contains the trained model parameters.

## 8. Restart the Environment Later

After closing CMD, reopen it and run:

```
wsl -d Ubuntu
```

Then:

```
cd ~/research/first-neural-network
source .venv/bin/activate
python train.py
```

There is no need to reinstall Python or PyTorch.

## 9. Workflow Summary

```
Windows CMD
    ↓
WSL 2 + Ubuntu
    ↓
Research Project Directory
    ↓
Python Virtual Environment
    ↓
Install PyTorch
    ↓
Create train.py
    ↓
Execute Training
    ↓
Verify Output
    ↓
Save Model Weights
```

## 10. Troubleshooting

|Problem|Solution|
|---|---|
|`torch: command not found`|Run `python train.py`, not `torch train.py`|
|`No module named 'torch'`|Activate `.venv` and install PyTorch|
|`No module named 'numpy'`|Run `python -m pip install numpy`|
|`train.py` produces no output|Check whether the file contains code|
|CMD accidentally closed|Reopen CMD, launch Ubuntu and reactivate `.venv`|
|Docker is stopped|Docker is not required for this experiment|

**Outcome:** A working local PyTorch training workflow with a saved neural network model.