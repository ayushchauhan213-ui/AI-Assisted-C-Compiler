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


class IRCodeGenerator:
    """Generates Three-Address Code (TAC) Intermediate Representation with constant folding."""

    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def generate(self, program):
        self.instructions = []
        for fn in program.functions:
            self.instructions.append(f"FUNC_BEGIN {fn.name}")
            for stmt in fn.body:
                self.gen_stmt(stmt)
            self.instructions.append(f"FUNC_END {fn.name}")
        return self.instructions

    def gen_stmt(self, stmt):
        if isinstance(stmt, VarDecl):
            if stmt.init_expr is not None:
                val = self.gen_expr(stmt.init_expr)
                self.instructions.append(f"{stmt.name} = {val}")
            else:
                self.instructions.append(f"{stmt.name} = 0")

        elif isinstance(stmt, Assignment):
            val = self.gen_expr(stmt.expr)
            self.instructions.append(f"{stmt.name} = {val}")

        elif isinstance(stmt, ReturnStmt):
            if stmt.expr is not None:
                val = self.gen_expr(stmt.expr)
                self.instructions.append(f"RETURN {val}")
            else:
                self.instructions.append("RETURN 0")

        elif isinstance(stmt, PrintfStmt):
            arg_vals = [self.gen_expr(arg) for arg in stmt.args]
            self.instructions.append(f"PRINT {stmt.format_str} | {', '.join(arg_vals)}")

        elif isinstance(stmt, IfStmt):
            cond = self.gen_expr(stmt.condition)
            else_label = self.new_label()
            end_label = self.new_label()
            self.instructions.append(f"IF_FALSE {cond} GOTO {else_label}")
            for s in stmt.then_branch:
                self.gen_stmt(s)
            self.instructions.append(f"GOTO {end_label}")
            self.instructions.append(f"LABEL {else_label}")
            if stmt.else_branch:
                for s in stmt.else_branch:
                    self.gen_stmt(s)
            self.instructions.append(f"LABEL {end_label}")

        elif isinstance(stmt, WhileStmt):
            start_label = self.new_label()
            end_label = self.new_label()
            self.instructions.append(f"LABEL {start_label}")
            cond = self.gen_expr(stmt.condition)
            self.instructions.append(f"IF_FALSE {cond} GOTO {end_label}")
            for s in stmt.body:
                self.gen_stmt(s)
            self.instructions.append(f"GOTO {start_label}")
            self.instructions.append(f"LABEL {end_label}")

    def gen_expr(self, expr):
        if isinstance(expr, NumberLiteral):
            return str(expr.value)
        if isinstance(expr, Identifier):
            return expr.name
        if isinstance(expr, BinaryOp):
            left = self.gen_expr(expr.left)
            right = self.gen_expr(expr.right)
            try:
                l_num = float(left) if "." in left else int(left)
                r_num = float(right) if "." in right else int(right)
                ops = {
                    "+": lambda a, b: a + b,
                    "-": lambda a, b: a - b,
                    "*": lambda a, b: a * b,
                    "/": lambda a, b: a // b if isinstance(a, int) and isinstance(b, int) else a / b,
                    "%": lambda a, b: a % b,
                    "==": lambda a, b: int(a == b),
                    "!=": lambda a, b: int(a != b),
                    "<": lambda a, b: int(a < b),
                    ">": lambda a, b: int(a > b),
                    "<=": lambda a, b: int(a <= b),
                    ">=": lambda a, b: int(a >= b),
                }
                if expr.op in ops:
                    return str(ops[expr.op](l_num, r_num))
            except ValueError:
                pass

            temp = self.new_temp()
            self.instructions.append(f"{temp} = {left} {expr.op} {right}")
            return temp
