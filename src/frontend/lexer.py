import re
from enum import Enum

class TokenType(Enum):
    KEYWORD = 1
    IDENTIFIER = 2
    NUMBER = 3
    OPERATOR = 4
    SEPARATOR = 5
    QUBIT = 6
    GATE = 7
    MEASURE = 8
    COMMENT = 9
    STRING = 10
    EOF = 11

class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column
        
    def __str__(self):
        return f"Token({self.type.name}, '{self.value}', {self.line}:{self.column})"

class QuantumLexer:
    def __init__(self):
        self.keywords = {
            'qubit', 'qreg', 'creg', 'gate', 'measure', 'reset', 
            'if', 'else', 'for', 'while', 'return', 'def', 'include'
        }
        self.gates = {
            'h', 'x', 'y', 'z', 's', 't', 'sdg', 'tdg', 'cx', 'cz', 
            'swap', 'ccx', 'cswap', 'rx', 'ry', 'rz', 'u1', 'u2', 'u3'
        }
        
        # Order matters! More specific patterns first
        self.token_specs = [
            (r'//.*', TokenType.COMMENT),
            (r'/\*.*?\*/', TokenType.COMMENT),
            (r'\"([^\\\n]|(\\.))*?\"', TokenType.STRING),
            (r'\'([^\\\n]|(\\.))*?\'', TokenType.STRING),
            (r'\d+\.\d*', TokenType.NUMBER),
            (r'\d+', TokenType.NUMBER),
            (r'[a-zA-Z_][a-zA-Z0-9_]*', None),
            (r'[+\-*/=<>!&|^~%]+', TokenType.OPERATOR),
            (r'[(){}\[\];,:.]', TokenType.SEPARATOR),
            (r'->', TokenType.OPERATOR),
            (r'\s+', None),  # Whitespace - should be skipped
        ]
        
        self.regex_patterns = []
        for pattern, token_type in self.token_specs:
            self.regex_patterns.append((re.compile(pattern), token_type))
    
    def tokenize_file(self, filename):
        with open(filename, 'r') as f:
            content = f.read()
        return self.tokenize(content)
    
    def tokenize(self, text):
        tokens = []
        line = 1
        column = 1
        pos = 0
        
        while pos < len(text):
            match = None
            for pattern, token_type in self.regex_patterns:
                regex_match = pattern.match(text, pos)
                if regex_match:
                    match = regex_match
                    value = match.group(0)
                    
                    # Skip comments and whitespace
                    if token_type == TokenType.COMMENT or token_type is None:
                        # Update position but don't add token
                        lines = value.count('\n')
                        if lines > 0:
                            line += lines
                            column = 1
                        else:
                            column += len(value)
                        
                        pos = match.end(0)
                        break
                    
                    # Determine token type for identifiers
                    if token_type is None:
                        if value in self.keywords:
                            token_type = TokenType.KEYWORD
                        elif value in self.gates:
                            token_type = TokenType.GATE
                        elif value == 'measure':
                            token_type = TokenType.MEASURE
                        else:
                            token_type = TokenType.IDENTIFIER
                    
                    # Add token
                    tokens.append(Token(token_type, value, line, column))
                    
                    # Update position
                    lines = value.count('\n')
                    if lines > 0:
                        line += lines
                        column = 1
                    else:
                        column += len(value)
                    
                    pos = match.end(0)
                    break
            
            if not match:
                # Show some context around the error
                context_start = max(0, pos - 10)
                context_end = min(len(text), pos + 10)
                context = text[context_start:context_end]
                raise SyntaxError(f"Invalid token at line {line}, column {column}: '{context}'")
        
        tokens.append(Token(TokenType.EOF, '', line, column))
        return tokens
