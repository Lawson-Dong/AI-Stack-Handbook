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
