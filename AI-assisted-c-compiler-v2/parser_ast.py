class ASTNode:
    pass


class Program(ASTNode):
    def __init__(self, includes, functions):
        self.includes = includes
        self.functions = functions


class FunctionDecl(ASTNode):
    def __init__(self, return_type, name, params, body, line):
        self.return_type = return_type
        self.name = name
        self.params = params
        self.body = body
        self.line = line


class VarDecl(ASTNode):
    def __init__(self, var_type, name, init_expr, line):
        self.var_type = var_type
        self.name = name
        self.init_expr = init_expr
        self.line = line


class Assignment(ASTNode):
    def __init__(self, name, expr, line):
        self.name = name
        self.expr = expr
        self.line = line


class ReturnStmt(ASTNode):
    def __init__(self, expr, line):
        self.expr = expr
        self.line = line


class PrintfStmt(ASTNode):
    def __init__(self, format_str, args, line):
        self.format_str = format_str
        self.args = args
        self.line = line


class IfStmt(ASTNode):
    def __init__(self, condition, then_branch, else_branch, line):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
        self.line = line


class WhileStmt(ASTNode):
    def __init__(self, condition, body, line):
        self.condition = condition
        self.body = body
        self.line = line


class BinaryOp(ASTNode):
    def __init__(self, left, op, right, line):
        self.left = left
        self.op = op
        self.right = right
        self.line = line


class NumberLiteral(ASTNode):
    def __init__(self, value, line):
        self.value = value
        self.line = line


class Identifier(ASTNode):
    def __init__(self, name, line):
        self.name = name
        self.line = line


class ParserError(Exception):
    def __init__(self, message, line, column, token_value=""):
        super().__init__(message)
        self.line = line
        self.column = column
        self.token_value = token_value


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos]

    def peek(self, offset=1):
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else self.tokens[-1]

    def consume(self, kind=None, value=None):
        tok = self.current()
        if kind and tok.kind != kind:
            raise ParserError(
                f"Expected token type {kind}, got {tok.kind} ('{tok.value}')",
                tok.line,
                tok.column,
                tok.value,
            )
        if value and tok.value != value:
            raise ParserError(
                f"Expected '{value}', got '{tok.value}'",
                tok.line,
                tok.column,
                tok.value,
            )
        self.pos += 1
        return tok

    def parse(self):
        includes = []
        functions = []

        while self.current().kind == "PREPROCESSOR":
            includes.append(self.consume("PREPROCESSOR").value)

        while self.current().kind != "EOF":
            functions.append(self.parse_function())

        return Program(includes, functions)

    def parse_function(self):
        type_tok = self.consume("KEYWORD")
        if type_tok.value not in ("int", "float", "double", "char", "void"):
            raise ParserError(
                f"Invalid return type '{type_tok.value}'",
                type_tok.line,
                type_tok.column,
                type_tok.value,
            )
        name_tok = self.consume("IDENTIFIER")
        self.consume("DELIMITER", "(")
        params = []
        while self.current().value != ")":
            p_type = self.consume("KEYWORD").value
            p_name = self.consume("IDENTIFIER").value
            params.append((p_type, p_name))
            if self.current().value == ",":
                self.consume("DELIMITER", ",")
        self.consume("DELIMITER", ")")
        body = self.parse_block()
        return FunctionDecl(type_tok.value, name_tok.value, params, body, type_tok.line)

    def parse_block(self):
        self.consume("DELIMITER", "{")
        stmts = []
        while self.current().value != "}" and self.current().kind != "EOF":
            stmts.append(self.parse_statement())
        self.consume("DELIMITER", "}")
        return stmts

    def parse_statement(self):
        tok = self.current()

        if tok.kind == "KEYWORD" and tok.value in ("int", "float", "double", "char"):
            return self.parse_var_decl()
        if tok.kind == "KEYWORD" and tok.value == "return":
            return self.parse_return()
        if tok.kind == "KEYWORD" and tok.value == "printf":
            return self.parse_printf()
        if tok.kind == "KEYWORD" and tok.value == "if":
            return self.parse_if()
        if tok.kind == "KEYWORD" and tok.value == "while":
            return self.parse_while()
        if tok.kind == "IDENTIFIER" and self.peek().value == "=":
            return self.parse_assignment()

        raise ParserError(
            f"Unexpected statement starting with '{tok.value}'",
            tok.line,
            tok.column,
            tok.value,
        )

    def parse_var_decl(self):
        type_tok = self.consume("KEYWORD")
        name_tok = self.consume("IDENTIFIER")
        init_expr = None
        if self.current().value == "=":
            self.consume("OP_SINGLE", "=")
            init_expr = self.parse_expression()
        self.consume("DELIMITER", ";")
        return VarDecl(type_tok.value, name_tok.value, init_expr, type_tok.line)

    def parse_assignment(self):
        name_tok = self.consume("IDENTIFIER")
        self.consume("OP_SINGLE", "=")
        expr = self.parse_expression()
        self.consume("DELIMITER", ";")
        return Assignment(name_tok.value, expr, name_tok.line)

    def parse_return(self):
        ret_tok = self.consume("KEYWORD", "return")
        expr = None
        if self.current().value != ";":
            expr = self.parse_expression()
        self.consume("DELIMITER", ";")
        return ReturnStmt(expr, ret_tok.line)

    def parse_printf(self):
        p_tok = self.consume("KEYWORD", "printf")
        self.consume("DELIMITER", "(")
        fmt_tok = self.consume("STRING_LIT")
        args = []
        while self.current().value == ",":
            self.consume("DELIMITER", ",")
            args.append(self.parse_expression())
        self.consume("DELIMITER", ")")
        self.consume("DELIMITER", ";")
        return PrintfStmt(fmt_tok.value, args, p_tok.line)

    def parse_if(self):
        if_tok = self.consume("KEYWORD", "if")
        self.consume("DELIMITER", "(")
        cond = self.parse_expression()
        self.consume("DELIMITER", ")")
        then_branch = self.parse_block()
        else_branch = None
        if self.current().kind == "KEYWORD" and self.current().value == "else":
            self.consume("KEYWORD", "else")
            else_branch = self.parse_block()
        return IfStmt(cond, then_branch, else_branch, if_tok.line)

    def parse_while(self):
        w_tok = self.consume("KEYWORD", "while")
        self.consume("DELIMITER", "(")
        cond = self.parse_expression()
        self.consume("DELIMITER", ")")
        body = self.parse_block()
        return WhileStmt(cond, body, w_tok.line)

    def parse_expression(self):
        return self.parse_comparison()

    def parse_comparison(self):
        node = self.parse_additive()
        while self.current().value in ("==", "!=", "<", ">", "<=", ">="):
            op = self.consume().value
            right = self.parse_additive()
            node = BinaryOp(node, op, right, node.line)
        return node

    def parse_additive(self):
        node = self.parse_multiplicative()
        while self.current().value in ("+", "-"):
            op = self.consume().value
            right = self.parse_multiplicative()
            node = BinaryOp(node, op, right, node.line)
        return node

    def parse_multiplicative(self):
        node = self.parse_primary()
        while self.current().value in ("*", "/", "%"):
            op = self.consume().value
            right = self.parse_primary()
            node = BinaryOp(node, op, right, node.line)
        return node

    def parse_primary(self):
        tok = self.current()
        if tok.kind in ("INT_LIT", "FLOAT_LIT"):
            self.consume()
            val = float(tok.value) if "." in tok.value else int(tok.value)
            return NumberLiteral(val, tok.line)
        if tok.kind == "IDENTIFIER":
            self.consume()
            return Identifier(tok.value, tok.line)
        if tok.value == "(":
            self.consume("DELIMITER", "(")
            expr = self.parse_expression()
            self.consume("DELIMITER", ")")
            return expr
        raise ParserError(
            f"Unexpected token in expression: '{tok.value}'",
            tok.line,
            tok.column,
            tok.value,
        )
