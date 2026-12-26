import json
import os
import urllib.request


class AIAssistant:
    """
    Hybrid AI Compiler Assistant:
    1. Built-in intelligent rule-based diagnostic engine (works 100% offline).
    2. Optional Gemini API integration when GEMINI_API_KEY is set in the environment.
    """

    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    def diagnose_error(self, error_type, message, line, source_code):
        lines = source_code.splitlines()
        snippet = ""
        start = max(0, line - 2)
        end = min(len(lines), line + 1)
        for idx in range(start, end):
            marker = ">>" if (idx + 1) == line else "  "
            snippet += f"{marker} {idx + 1:3d} | {lines[idx]}\n"

        offline_advice = self._rule_based_diagnosis(error_type, message, line, lines)

        if self.api_key:
            llm_advice = self._call_gemini(
                f"You are an expert C compiler assistant. A student's C program failed with "
                f"{error_type} on line {line}: '{message}'.\nCode context:\n{snippet}\n"
                f"Explain the root cause simply and show the exact corrected line(s)."
            )
            if llm_advice:
                return {"source": "Gemini AI + Static Diagnostics", "snippet": snippet, "explanation": llm_advice}

        return {"source": "Rule-Based AI Engine (Offline)", "snippet": snippet, "explanation": offline_advice}

    def suggest_optimizations(self, warnings, ir_instructions, source_code):
        suggestions = []

        for w in warnings:
            if w.category == "Optimization":
                suggestions.append(
                    f"Line {w.line}: {w.message} Removing unused variables reduces stack frame memory."
                )
            elif w.category == "UninitializedVar":
                suggestions.append(
                    f"Line {w.line}: {w.message} Initialize it at declaration (e.g., int x = 0;) to avoid garbage values."
                )
            elif w.category == "FormatMismatch":
                suggestions.append(
                    f"Line {w.line}: {w.message} Match every %d/%f specifier with a corresponding variable."
                )
            else:
                suggestions.append(f"Line {w.line}: {w.message}")

        if not suggestions:
            suggestions.append("Code looks clean! Constant folding optimization was applied during IR generation.")

        if self.api_key:
            llm_review = self._call_gemini(
                f"Review this C code and suggest 2 concise improvements for readability or performance:\n\n{source_code}"
            )
            if llm_review:
                suggestions.append(f"AI Code Review:\n{llm_review}")

        return suggestions

    def _rule_based_diagnosis(self, error_type, message, line, lines):
        target_line = lines[line - 1].strip() if 0 < line <= len(lines) else ""
        prev_line = lines[line - 2].strip() if 1 < line <= len(lines) else ""

        if "Expected ';'" in message:
            return (
                f"Missing semicolon detected around line {line}. "
                f"Check the end of line {line - 1} ('{prev_line}') — in C, every statement must end with ';'."
            )
        if "Undeclared variable" in message:
            var_name = message.split("'")[1] if "'" in message else "variable"
            return (
                f"Variable '{var_name}' was used before being declared. "
                f"Declare its data type first, e.g., `int {var_name} = 0;` before line {line}."
            )
        if "Redeclaration" in message:
            var_name = message.split("'")[1] if "'" in message else "variable"
            return (
                f"'{var_name}' is already declared in this scope. "
                f"Remove the type keyword (like `int`) if you only want to reassign its value."
            )
        if "Division or modulo by zero" in message:
            return (
                f"Compile-time division by zero on line {line} ('{target_line}'). "
                f"Ensure the divisor is non-zero or add an `if (divisor != 0)` guard."
            )
        if "Unexpected character" in message:
            return (
                f"Invalid symbol found on line {line} ('{target_line}'). "
                f"Check for stray characters or smart quotes copied from rich text."
            )
        return (
            f"{error_type} on line {line} ('{target_line}'): {message}. "
            f"Verify matching braces {{}}, parentheses (), and statement terminators ';'."
        )

    def _call_gemini(self, prompt):
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-2.5-flash:generateContent?key={self.api_key}"
        )
        payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            return None
