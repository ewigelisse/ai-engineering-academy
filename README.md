# AI Engineering Academy

My workspace and portfolio for the **Eduperia AI Engineering Academy**.

## About me

- **Name:** Muhterem Hoser
- **Academy:** Eduperia AI Engineering Academy
- **Program:** 9-month, project-based program
- **Current session:** Session 06 — NumPy Fundamentals
- **Latest project:** Mini Project 04 — Invoice Portfolio NumPy Analytics v0.5

## About this repository

This repository contains my work for the academy. Each session has its own folder.

```
ai-engineering-academy/
├── README.md
├── .gitignore
├── 01-introduction/
│   └── hello_ai.py                              # Session 01: workspace setup
├── 02-python/
│   ├── task02-invoice-status/                   # Session 02: one invoice
│   ├── mini-project-01-invoice-portfolio/       # Session 03: v0.2, list of invoices
│   ├── mini-project-02-invoice-portfolio/       # Session 04: v0.3, functions, CSV, JSON
│   └── mini-project-03-invoice-portfolio-oop/   # Session 05: v0.4, classes and unittest
└── 03-numpy/
    └── mini-project-04-invoice-numpy-analytics/ # Session 06: v0.5, NumPy analytics
```

Each mini project has its own README with run instructions and a `test_evidence.md`.

## Requirements

- Python 3.11 or newer
- Git
- VS Code with the Python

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

2. Run the first program:

   ```bash
   python3 01-introduction/hello_ai.py
   ```

   On Windows, use `python` or `py` instead of `python3`.

3. When asked, type your name and press **Enter**.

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
