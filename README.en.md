# AI-Stack-Handbook

**A practical guide to the AI stack** · English | [简体中文](README.md)

I use this handbook to work through questions that come up in AI projects and algorithm research. The notes connect mathematical reasoning with implementations and experiments. This edition includes the English translations of my Chinese notes alongside material originally written in English.

## Start with a training run

Consider an image classifier. Which features can you derive from the raw data? Which parts of the pretrained model need a different learning rate? Once training starts, what keeps gradients in memory? Each question leads into a different part of the stack.

| Track | Guiding question | Role in a project |
| --- | --- | --- |
| AI Model & Algorithm | What does the model learn, and how do we measure improvement? | Choose architectures, learning methods and evaluation criteria |
| AI Infrastructure | How can we train and serve the model efficiently? | Supply compute, memory management and runtime support |
| Data Infrastructure | Where do inputs come from, and how do we assess quality? | Produce, organize, validate and manage data |

These tracks describe the long-term scope. Current data notes focus on feature requirements and loading batches for training. Data production, versioning and systematic quality checks are future topics.

<!-- AUTO-GENERATED-INDEX:START -->

## Knowledge map

- **Models and algorithms** · [Normal equations and parameter estimation](docs/en/notes/parameter-estimation.md) · [Dropout at training and inference time](docs/en/notes/dropout.md) · [ResNet fine-tuning with parameter groups](docs/en/notes/resnet-fine-tuning.md) · [Soft voting and label prediction](docs/en/notes/soft-voting.md)
- **AI infrastructure** · [How an LLM inference request is processed](AI%20Infra/AI%20Infra%20notes.md) · [Gradients, GPU memory and weight storage](docs/en/notes/gpu-memory.md) · [Training and evaluation loops with DataLoader](docs/en/notes/training-loop.md)
- **Data infrastructure** · [Identifying features in raw data](docs/en/notes/feature-engineering.md) · [Training and evaluation loops with DataLoader](docs/en/notes/training-loop.md)

## Hands-on work

- [ResNet fine-tuning with parameter groups](docs/en/notes/resnet-fine-tuning.md)
- [Soft voting and label prediction](docs/en/notes/soft-voting.md)
- [Training and evaluation loops with DataLoader](docs/en/notes/training-loop.md)

<details>
<summary>Browse 8 notes by folder</summary>

- **AI Infrastructure**
  - [How an LLM inference request is processed](AI%20Infra/AI%20Infra%20notes.md)
- **Machine Learning**
  - [Normal equations and parameter estimation](docs/en/notes/parameter-estimation.md)
- **Deep Learning**
  - **Deep Learning Handbook**
    - [Dropout at training and inference time](docs/en/notes/dropout.md)
    - [Identifying features in raw data](docs/en/notes/feature-engineering.md)
    - [Gradients, GPU memory and weight storage](docs/en/notes/gpu-memory.md)
    - [Training and evaluation loops with DataLoader](docs/en/notes/training-loop.md)
    - [ResNet fine-tuning with parameter groups](docs/en/notes/resnet-fine-tuning.md)
    - [Soft voting and label prediction](docs/en/notes/soft-voting.md)

</details>

<!-- AUTO-GENERATED-INDEX:END -->

The hands-on index points to implementations and analysis inside the notes. One exercise can span several tracks. Projects and attachments awaiting publication review are omitted.

## Learning philosophy

**Learning by Doing** starts with a question I can test. I turn **Theory into Practice** by writing code and use **Experiment-driven Learning** to check my assumptions. Constraints in working systems lead to new questions for **Research through Engineering**. Revisiting the notes after each experiment supports **Continuous Improvement**.

**Theory → Implementation → Experiment → Engineering → Reflection → Knowledge**

## Reading and contributing

- On GitHub, choose a topic from the knowledge map or expand the folder list. The [guide to the map](docs/en/knowledge-structure.md) explains how topics are organized.
- In Obsidian, open a local copy of the repository as a vault and start with `README.en.md`. The navigation requires no community plugins.
- In VS Code, open the repository root and use Markdown Preview to follow relative links. The [maintenance guide](docs/en/maintenance.md) covers editing and local checks.

These personal learning and research notes evolve with each project. Some interpretations may be mistaken and some examples and conclusions still need testing. Corrections with supporting evidence are welcome through issues and pull requests. Please read the [contribution guide](docs/en/contributing.md) first.

## Author and license

[Lawson Dong](https://github.com/Lawson-Dong) · Undergraduate Student at UC San Diego

See the repository’s [LICENSE](LICENSE). Check the original terms for third-party images, papers, textbooks and quoted code.
