from parser_ast import (
    Assignment,
    BinaryOp,
    Identifier,
    IfStmt,
    NumberLiteral,
    PrintfStmt,
    ReturnStmt,
    VarDecl,
    WhileStmt,
)


class SemanticWarning:
    def __init__(self, message, line, category="Warning"):
        self.message = message
        self.line = line
        self.category = category

    def __repr__(self):
        return f"[{self.category}] Line {self.line}: {self.message}"


class SemanticError(Exception):
    def __init__(self, message, line):
        super().__init__(message)
        self.line = line


class SemanticAnalyzer:
    def __init__(self):
        self.symbols = {}
        self.warnings = []

    def analyze(self, program):
        has_main = False
        for fn in program.functions:
            if fn.name == "main":
                has_main = True
            self.analyze_function(fn)

        if not has_main:
            self.warnings.append(
                SemanticWarning("No 'main' function found in source file.", 1, "Structure")
            )
        return self.warnings

    def analyze_function(self, fn):
        self.symbols = {}
        for p_type, p_name in fn.params:
            self.symbols[p_name] = {"type": p_type, "initialized": True, "used": False, "line": fn.line}

        has_return = False
        for stmt in fn.body:
            if isinstance(stmt, ReturnStmt):
                has_return = True
            self.analyze_stmt(stmt)

        if fn.return_type != "void" and not has_return:
            self.warnings.append(
                SemanticWarning(
                    f"Function '{fn.name}' has non-void return type '{fn.return_type}' but no top-level return statement.",
                    fn.line,
                    "ControlFlow",
                )
            )

        for var_name, info in self.symbols.items():
            if not info["used"]:
                self.warnings.append(
                    SemanticWarning(
                        f"Unused variable '{var_name}' declared.",
                        info["line"],
                        "Optimization",
                    )
                )

    def analyze_stmt(self, stmt):
        if isinstance(stmt, VarDecl):
            if stmt.name in self.symbols:
                raise SemanticError(f"Redeclaration of variable '{stmt.name}'.", stmt.line)
            initialized = stmt.init_expr is not None
            if initialized:
                self.analyze_expr(stmt.init_expr)
            self.symbols[stmt.name] = {
                "type": stmt.var_type,
                "initialized": initialized,
                "used": False,
                "line": stmt.line,
            }

        elif isinstance(stmt, Assignment):
            if stmt.name not in self.symbols:
                raise SemanticError(f"Undeclared variable '{stmt.name}' assigned.", stmt.line)
            self.analyze_expr(stmt.expr)
            self.symbols[stmt.name]["initialized"] = True

        elif isinstance(stmt, ReturnStmt):
            if stmt.expr:
                self.analyze_expr(stmt.expr)

        elif isinstance(stmt, PrintfStmt):
            specifiers = (
                stmt.format_str.count("%d")
                + stmt.format_str.count("%f")
                + stmt.format_str.count("%s")
                + stmt.format_str.count("%c")
            )
            if specifiers != len(stmt.args):
                self.warnings.append(
                    SemanticWarning(
                        f"printf format string expects {specifiers} argument(s), but {len(stmt.args)} provided.",
                        stmt.line,
                        "FormatMismatch",
                    )
                )
            for arg in stmt.args:
                self.analyze_expr(arg)

        elif isinstance(stmt, IfStmt):
            self.analyze_expr(stmt.condition)
            for s in stmt.then_branch:
                self.analyze_stmt(s)
            if stmt.else_branch:
                for s in stmt.else_branch:
                    self.analyze_stmt(s)

        elif isinstance(stmt, WhileStmt):
            self.analyze_expr(stmt.condition)
            for s in stmt.body:
                self.analyze_stmt(s)

    def analyze_expr(self, expr):
        if isinstance(expr, NumberLiteral):
            return
        if isinstance(expr, Identifier):
            if expr.name not in self.symbols:
                raise SemanticError(f"Use of undeclared variable '{expr.name}'.", expr.line)
            if not self.symbols[expr.name]["initialized"]:
                self.warnings.append(
                    SemanticWarning(
                        f"Variable '{expr.name}' might be used uninitialized.",
                        expr.line,
                        "UninitializedVar",
                    )
                )
            self.symbols[expr.name]["used"] = True
        elif isinstance(expr, BinaryOp):
            self.analyze_expr(expr.left)
            self.analyze_expr(expr.right)
            if expr.op in ("/", "%") and isinstance(expr.right, NumberLiteral) and expr.right.value == 0:
                raise SemanticError("Division or modulo by zero detected at compile time.", expr.line)
