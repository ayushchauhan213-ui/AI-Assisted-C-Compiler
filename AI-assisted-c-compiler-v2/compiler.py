import argparse
import sys

from ai_assistant import AIAssistant
from ir_codegen import IRCodeGenerator
from lexer import LexerError, tokenize
from parser_ast import Parser, ParserError
from semantic import SemanticAnalyzer, SemanticError


def compile_source(source_code, show_tokens=False, show_ir=False):
    ai = AIAssistant()
    print("=== AI-Assisted C Compiler ===\n")

    # 1. Lexical Analysis
    try:
        tokens = tokenize(source_code)
        if show_tokens:
            print("[1/4] Lexical Tokens:")
            for t in tokens:
                print(f"  {t}")
            print()
    except LexerError as e:
        diag = ai.diagnose_error("LexerError", str(e), e.line, source_code)
        print(f"[ERROR] Lexical Error at line {e.line}, col {e.column}: {e}")
        print(f"\nCode Context:\n{diag['snippet']}")
        print(f"AI Assistant ({diag['source']}):\n  {diag['explanation']}")
        return False

    # 2. Syntax Analysis (AST)
    try:
        parser = Parser(tokens)
        ast = parser.parse()
        print("[2/4] Syntax Analysis: Passed (AST constructed)")
    except ParserError as e:
        diag = ai.diagnose_error("SyntaxError", str(e), e.line, source_code)
        print(f"[ERROR] Syntax Error at line {e.line}, col {e.column}: {e}")
        print(f"\nCode Context:\n{diag['snippet']}")
        print(f"AI Assistant ({diag['source']}):\n  {diag['explanation']}")
        return False

    # 3. Semantic Analysis
    try:
        analyzer = SemanticAnalyzer()
        warnings = analyzer.analyze(ast)
        print(f"[3/4] Semantic Analysis: Passed ({len(warnings)} warning(s))")
    except SemanticError as e:
        diag = ai.diagnose_error("SemanticError", str(e), e.line, source_code)
        print(f"[ERROR] Semantic Error at line {e.line}: {e}")
        print(f"\nCode Context:\n{diag['snippet']}")
        print(f"AI Assistant ({diag['source']}):\n  {diag['explanation']}")
        return False

    # 4. IR Code Generation + Optimization
    codegen = IRCodeGenerator()
    ir_code = codegen.generate(ast)
    print(f"[4/4] IR Generation: Success ({len(ir_code)} TAC instructions generated)\n")

    if show_ir:
        print("--- Three-Address Code (IR) ---")
        for instr in ir_code:
            print(f"  {instr}")
        print()

    # AI Optimization & Warning Report
    print("--- AI Compiler Insights ---")
    suggestions = ai.suggest_optimizations(warnings, ir_code, source_code)
    for idx, s in enumerate(suggestions, 1):
        print(f"  {idx}. {s}")

    return True


def main():
    arg_parser = argparse.ArgumentParser(description="AI-Assisted C Compiler")
    arg_parser.add_argument("file", help="Path to the .c source file")
    arg_parser.add_argument("--tokens", action="store_true", help="Print lexer tokens")
    arg_parser.add_argument("--ir", action="store_true", help="Print generated Three-Address Code IR")
    args = arg_parser.parse_args()

    try:
        with open(args.file, "r", encoding="utf-8") as f:
            source_code = f.read()
    except FileNotFoundError:
        print(f"File not found: {args.file}")
        sys.exit(1)

    success = compile_source(source_code, show_tokens=args.tokens, show_ir=args.ir)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
