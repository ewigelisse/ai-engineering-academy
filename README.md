# AI Engineering Academy

My workspace and portfolio for the **Eduperia AI Engineering Academy**.

## About me

- **Name:** Muhterem Hoser
- **Academy:** Eduperia AI Engineering Academy
- **Program:** 9-month, project-based program (Learn → Build → Review → Apply)
- **Current session:** Session 01 — Introduction to AI Engineering
- **Assignment:** Assignment 01 — AI Engineering Workspace Setup

## About this repository

This repository contains my work for the academy. Each session has its own folder.
Session 01 sets up the development environment (Python, Git, VS Code, GitHub)
and runs a first Python program.

```
ai-engineering-academy/
├── README.md
├── .gitignore
└── 01-introduction/
    └── hello_ai.py
```

## Requirements

- Python 3.11 or newer
- Git
- VS Code with the Python and Pylance extensions (recommended)

Check your versions:

```bash
python3 --version
git --version
```

On Windows, use `python --version` or `py --version`.

## How to run

1. Clone the repository and go into the folder:

   ```bash
   git clone https://github.com/<your-username>/ai-engineering-academy.git
   cd ai-engineering-academy
   ```

2. (Optional) Create and activate a virtual environment. The program uses only
   the Python standard library, so no packages need to be installed.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # macOS / Linux
   # .venv\Scripts\Activate.ps1     # Windows PowerShell
   ```

3. Run the first program:

   ```bash
   python3 01-introduction/hello_ai.py
   ```

   On Windows, use `python` or `py` instead of `python3`.

4. When asked, type your name and press **Enter**.

### Example output

```
Welcome to Eduperia AI Engineering Academy!
Enter your name: Alex
Hello, Alex!
Your AI Engineering journey starts today.
```

## Security

Secrets, API keys and `.env` files are never committed. The `.gitignore` excludes
`.venv/`, `__pycache__/`, `*.pyc` and `.env`.
