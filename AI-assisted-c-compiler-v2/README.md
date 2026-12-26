# AI-Assisted C Compiler

A modular C compiler written in Python featuring a **Lexer**, **Recursive-Descent Parser (AST)**, **Semantic Analyzer**, **Three-Address Code (TAC) IR Generator with Constant Folding**, and a **Hybrid AI Diagnostic Assistant** (offline rule-based + optional Gemini API integration).

## Project Structure

- `lexer.py` — Tokenizes C source code with line/column tracking.
- `parser_ast.py` — Builds an Abstract Syntax Tree (AST) and catches syntax errors.
- `semantic.py` — Checks variable declarations, initialization, types, unused variables, and division by zero.
- `ir_codegen.py` — Generates Three-Address Code (TAC) IR and performs compile-time constant folding.
- `ai_assistant.py` — Explains compiler errors with code context and suggests fixes/optimizations.
- `compiler.py` — Main CLI runner.
- `examples/valid.c` — Sample working C program with an unused variable warning.
- `examples/buggy.c` — Sample C program with a missing semicolon to test AI diagnostics.
- `.github/workflows/ci.yml` — Automated GitHub Actions test workflow.

## How to Run

1. **Compile a valid C file (with IR & tokens):**
   ```bash
   python compiler.py examples/valid.c --tokens --ir
   ```

2. **Test AI error diagnosis on a buggy C file:**
   ```bash
   python compiler.py examples/buggy.c
   ```

3. **Optional — Enable Live Gemini AI Explanations:**
   Set your `GEMINI_API_KEY` environment variable before running:
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   python compiler.py examples/buggy.c
   ```
   *(If `GEMINI_API_KEY` is not set, it automatically uses the built-in offline AI diagnostic engine.)*
