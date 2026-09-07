# project-name

Short description of what this project does.

## Structure

```
├── data/            # Raw and processed data (not versioned)
├── logic/           # Core business logic
│   ├── data_io.py   # Load/save helpers
│   └── preprocessing.py
├── notebooks/       # Exploratory notebooks
├── src/             # Scripts and entrypoints
├── requirements.txt
└── CLAUDE.md        # AI assistant context
```

## Setup

### Virtual environment (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

### Jupyter kernel

The notebooks in `notebooks/` expect a kernel backed by this project's
`.venv`, so they see the same pinned dependencies as the rest of the project
(`jupyter>=1.1,<2.0` and `ipykernel>=7.3,<8.0` come from `requirements.txt`).

Create the kernel once, from the project root, with the virtual environment
active:

```powershell
.venv\Scripts\Activate.ps1
python -m ipykernel install --user `
    --name designbasedinference-venv `
    --display-name "Python (DesignBasedInference)"
```

Confirm it was registered:

```powershell
jupyter kernelspec list
```

### Activating the kernel

- **Jupyter Lab / Notebook** — launch with `jupyter lab` from the project
  root, open a notebook, then pick **Python (DesignBasedInference)** from the
  kernel picker (top right, or *Kernel → Change Kernel*).
- **VS Code** — open the notebook and choose **Select Kernel → Jupyter Kernel
  → Python (DesignBasedInference)**.

The notebooks add the repository root to `sys.path` themselves, so
`from logic...` imports work as long as this kernel is selected.

To remove the kernel again:

```powershell
jupyter kernelspec uninstall designbasedinference-venv
```

### Initialize Claude Code

```powershell
C:\Users\Sebastian\.local\bin\claude
```

Run this from the project root. Claude will pick up `CLAUDE.md` automatically for project context.
