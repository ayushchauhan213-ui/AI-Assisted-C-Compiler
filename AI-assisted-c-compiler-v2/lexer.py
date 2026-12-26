import re

TOKEN_SPEC = [
    ("PREPROCESSOR", r"#.*"),
    ("COMMENT_MULTI", r"/\*[\s\S]*?\*/"),
    ("COMMENT_SINGLE", r"//.*"),
    ("KEYWORD", r"\b(?:int|float|double|char|void|if|else|while|for|return|printf|scanf)\b"),
    ("FLOAT_LIT", r"\b\d+\.\d+\b"),
    ("INT_LIT", r"\b\d+\b"),
    ("STRING_LIT", r'"(?:\\.|[^"\\])*"'),
    ("CHAR_LIT", r"'(?:\\.|[^'\\])'"),
    ("IDENTIFIER", r"\b[a-zA-Z_][a-zA-Z0-9_]*\b"),
    ("OP_MULTI", r"==|!=|<=|>=|&&|\|\||\+\+|--|\+=|-=|\*=|/="),
    ("OP_SINGLE", r"[+\-*/%=<>!&|]"),
    ("DELIMITER", r"[;{},()\[\]]"),
    ("NEWLINE", r"\n"),
    ("SKIP", r"[ \t\r]+"),
    ("MISMATCH", r"."),
]

MASTER_REGEX = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC))


class Token:
    def __init__(self, kind, value, line, column):
        self.kind = kind
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.kind}, {self.value!r}, line={self.line}, col={self.column})"


class LexerError(Exception):
    def __init__(self, message, line, column):
        super().__init__(message)
        self.line = line
        self.column = column


def tokenize(code):
    tokens = []
    line_num = 1
    line_start = 0

    for match in MASTER_REGEX.finditer(code):
        kind = match.lastgroup
        value = match.group()
        column = match.start() - line_start + 1

        if kind == "NEWLINE":
            line_start = match.end()
            line_num += 1
        elif kind in ("SKIP", "COMMENT_SINGLE", "COMMENT_MULTI"):
            line_num += value.count("\n")
            if "\n" in value:
                line_start = match.start() + value.rfind("\n") + 1
        elif kind == "PREPROCESSOR":
            tokens.append(Token(kind, value.strip(), line_num, column))
        elif kind == "MISMATCH":
            raise LexerError(f"Unexpected character '{value}'", line_num, column)
        else:
            tokens.append(Token(kind, value, line_num, column))

    tokens.append(Token("EOF", "", line_num, 1))
    return tokens
