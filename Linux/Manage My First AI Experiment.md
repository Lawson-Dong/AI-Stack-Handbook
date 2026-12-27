Starting with a new cmd:
*(Local illustration omitted.)*

input: 
`wsl -d Ubuntu`

And then I can see:
*(Local illustration omitted.)*

I used the project from [Training Deep Neural Networks](Training%20Deep%20Neural%20Networks.md).
```
cd ~/research/first-neural-network
pwd
ls -la
```

And I saw:
*(Local illustration omitted.)*

We want the project become into the following structure:
*(Local illustration omitted.)*

input
```
mkdir -p checkpoints logs      #create two folders(checkpoints and logs)
cp xor_model.pth checkpoints/  #copy the model into the folder checkpoints/
ls checkpoints                 #show the context of the folder
```

And I saw:
*(Local illustration omitted.)*

`xor_model.pth` represents me successfully copied the deep neural network model(weights and bias) into `checkpoints/` folder

*(Local illustration omitted.)*
When I executed:
`ls -lh xor_model.pth checkpoints/xor_model.pth`
You can write`-lh`as`-l -h`
*(Local illustration omitted.)*
*(Local illustration omitted.)*
I can see the file size of two file `xor_model.pth` and `checkpoints/xor_model.pth`
*(Local illustration omitted.)*

I wanted to save the training diary. I executed:
```
source .venv/bin/activate
python train.py > logs/training.log 2>&1
```
*(Local illustration omitted.)*
*(Local illustration omitted.)*
*(Local illustration omitted.)*
And we can download the NumPy environment to take a look of the training diary:
```
python -m pip install numpy
cat logs/training.log
```
`cat`is a very useful Linux command. It is from 'concatenate'. Its usage is to read the file and directly show in the terminal.

And we also have other commands that relate to the display of the file:
*(Local illustration omitted.)*


*(Local illustration omitted.)*

A very useful Linux command:
`tail -n 5 logs/training.log`
It can show the last 5 rows of the training diary

If we want to use several hours to train a large DNN model, we can use:
`tail -f logs/training.log`



If we want to use NumPy environment, the standard workflow is to activate the virtual environment and download the NumPy in virtual environment.
- Activate the virtual environment
	`source .venv/bin/activate`
- Download NumPy
	`python -m pip install numpy`
- Verify your downloading
	`python -c "import numpy;print(numpy._version_)"`



And it is time to introduce the relationship between virtual environment and Linux file system

A Python virtual environment is mainly used to isolate project dependencies, manage installed Python packages, and provide access to a specific Python interpreter through its own executables.
```

first-neural-network/
│
├── .venv/            # Python environment
│   ├── bin/          # Python executables and scripts
|	│   ├── python    # Python interpreter executable 
|	|	|── pip       # Python package installer
│   │   └── activate  # Shell script to activate the virtual environment
│   │
│   ├── lib/          # Python packages
│
├── train.py
├── checkpoints/
|   ├── xor_model.pth
|
└── logs/
	├── training.log  # Neural network training logs


```

`.venv` is actually just a folder inside the project. Activating it does not prevent Python or the shell from accessing other files in the same project.

expriment:
```
# Step 1: Navigate to the project directory
cd ~/research/first-neural-network

# Step 2: Check the current directory and Python executable
pwd
which python3

# Step 3: Activate the virtual environment
source .venv/bin/activate

# Step 4: Check the directory, Python executable, and model file again
pwd
which python
ls xor_model.pth
```

*(Local illustration omitted.)*

Observations:
- `pwd`: The output remains unchanged, indicating that the current working directory has not changed.
- `which python`: The command now points to the Python executable inside `.venv/bin/`.
- `ls xor_model.pth`: The model file is still accessible even after activating the virtual environment.

Conclusion:
A Python virtual environment changes which Python executable and installed packages are used, but it does not isolate or modify the Linux file system.