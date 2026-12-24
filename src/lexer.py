
from src.tokens import Token, TokenType, KEYWORDS
from src.errors import lexical_error


class Lexer:
    def __init__(self, source):
        self.source = source

        self.tokens = []
        self.errors = []

        self.start = 0
        self.current = 0

        self.line = 1
        self.column = 1

        self.start_line = 1
        self.start_column = 1

    def scan_tokens(self):
        while not self.is_at_end():
            self.start = self.current
            self.start_line = self.line
            self.start_column = self.column

            self.scan_token()

        # Add a synthetic NEWLINE if the final line
        # does not end with a newline character.
        if (
            len(self.source) > 0
            and not self.source.endswith("\n")
        ):
            self.tokens.append(
                Token(
                    TokenType.NEWLINE,
                    "",
                    None,
                    self.line,
                    self.column
                )
            )

        # Always add EOF
        self.tokens.append(
            Token(
                TokenType.EOF,
                "",
                None,
                self.line,
                self.column
            )
        )

        return self.tokens, self.errors

    def scan_token(self):
        char = self.advance()

        # Ignore spaces and tabs
        if char in (" ", "\t"):
            return

        # Newline: LF
        if char == "\n":
            self.add_token(TokenType.NEWLINE, None)
            self.line += 1
            self.column = 1
            return

        # Windows newline: CRLF
        if char == "\r":
            if self.peek() == "\n":
                self.advance()
                self.add_token(TokenType.NEWLINE, None)
                self.line += 1
                self.column = 1
            else:
                self.errors.append(
                    lexical_error(
                        "Invalid character '\\r'",
                        self.start_line,
                        self.start_column
                    )
                )
            return

        # Comments
        if char == "#":
            while (
                not self.is_at_end()
                and self.peek() not in ("\n", "\r")
            ):
                self.advance()
            return

        # Single-character tokens
        if char == "+":
            self.add_token(TokenType.PLUS)
            return

        if char == "-":
            self.add_token(TokenType.MINUS)
            return

        if char == "*":
            self.add_token(TokenType.STAR)
            return

        if char == "/":
            self.add_token(TokenType.SLASH)
            return

        if char == "(":
            self.add_token(TokenType.LPAREN)
            return

        if char == ")":
            self.add_token(TokenType.RPAREN)
            return

        # String
        if char == '"':
            self.scan_string()
            return

        # Number
        if char.isdigit() and char.isascii():
            self.scan_number()
            return

        # Keywords or unknown words
        if (
            (char.isalpha() and char.isascii())
            or char == "_"
        ):
            self.scan_word()
            return

        # Invalid character
        self.errors.append(
            lexical_error(
                f"Invalid character '{char}'",
                self.start_line,
                self.start_column
            )
        )

    def scan_string(self):
        while not self.is_at_end():
            if self.peek() in ("\n", "\r"):
                break

            if self.peek() == '"':
                self.advance()

                lexeme = self.source[self.start:self.current]
                value = lexeme[1:-1]

                self.add_token(TokenType.STRING, value)
                return

            self.advance()

        # Reached newline or EOF without closing quote
        self.errors.append(
            lexical_error(
                "Unterminated string",
                self.start_line,
                self.start_column
            )
        )

    def scan_number(self):
        while (
            self.peek().isdigit()
            and self.peek().isascii()
        ):
            self.advance()

        lexeme = self.source[self.start:self.current]

        try:
            value = int(lexeme)
        except ValueError:
            self.errors.append(
                lexical_error(
                    "Number literal is too large.",
                    self.start_line,
                    self.start_column
                )
            )
            return

        self.add_token(TokenType.NUMBER, value)

    def scan_word(self):
        while (
            (
                self.peek().isalnum()
                and self.peek().isascii()
            )
            or self.peek() == "_"
        ):
            self.advance()

        lexeme = self.source[self.start:self.current]

        if lexeme in KEYWORDS:
            self.add_token(KEYWORDS[lexeme])
        else:
            self.errors.append(
                lexical_error(
                    f"Unknown word '{lexeme}'",
                    self.start_line,
                    self.start_column
                )
            )

    def add_token(self, token_type, literal=None):
        lexeme = self.source[self.start:self.current]

        self.tokens.append(
            Token(
                token_type,
                lexeme,
                literal,
                self.start_line,
                self.start_column
            )
        )

    def advance(self):
        char = self.source[self.current]
        self.current += 1
        self.column += 1
        return char

    def peek(self):
        if self.is_at_end():
            return "\0"

        return self.source[self.current]

    def is_at_end(self):
        return self.current >= len(self.source)
