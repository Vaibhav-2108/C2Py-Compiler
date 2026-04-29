import re

# Token Class
class Token:
    def __init__(self, type, value, line):
        self.type = type
        self.value = value
        self.line = line

    def __repr__(self):
        return f"{self.type}({self.value})"



# Token Specifications
TOKEN_SPECIFICATION = [
    ('INCREMENT', r'\+\+'),
    ('DECREMENT', r'--'),
    ('LE', r'<='),         
    ('GE', r'>='),
    ('EQ', r'=='),
    ('AND', r'&&'),
    ('OR', r'\|\|'),
    ('NUMBER', r'\d+(\.\d+)?'),
    ('STRING',   r'"[^"]*"'),
    ('ID',       r'[A-Za-z_]\w*'),
    ('ASSIGN',   r'='),
    ('PLUS',     r'\+'),
    ('MINUS',    r'-'),
    ('MUL',      r'\*'),
    ('DIV',      r'/'),
    ('GT',       r'>'),
    ('LT',       r'<'),
    ('LPAREN',   r'\('),
    ('RPAREN',   r'\)'),
    ('LBRACE',   r'\{'),
    ('RBRACE',   r'\}'),
    ('AMP', r'&'),
    ('SEMICOLON',r';'),
    ('COMMA',    r','),
    ('NEWLINE',  r'\n'),
    ('SKIP',     r'[ \t]+'),
    ('MISMATCH', r'.'),
]


# Keywords
KEYWORDS = {
    'int': 'INT',
    'float': 'FLOAT',
    'double': 'DOUBLE',
    'char': 'CHAR',

    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'for': 'FOR',
    'printf': 'PRINTF',
    'scanf': 'SCANF',
    'return': 'RETURN'
}


# Lexer Function
def tokenize(code):

    token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPECIFICATION)
    line_num = 1
    tokens = []

    for match in re.finditer(token_regex, code):
        kind = match.lastgroup
        value = match.group()

        if kind == 'NUMBER':

            if '.' in value:
                tokens.append(Token('NUMBER', float(value), line_num))
            else:
                tokens.append(Token('NUMBER', int(value), line_num))

        elif kind == 'ID':
            if value in KEYWORDS:
                tokens.append(Token(KEYWORDS[value], value, line_num))
            else:
                tokens.append(Token('IDENTIFIER', value, line_num))

        elif kind == 'STRING':
            tokens.append(Token('STRING', value, line_num))

        elif kind in ('INCREMENT','DECREMENT','EQ','LE','GE','AND','OR','PLUS','MINUS','MUL','DIV','ASSIGN','GT','LT'):
            tokens.append(Token(kind, value, line_num))

        elif kind in ('LPAREN','RPAREN','LBRACE','RBRACE','SEMICOLON','COMMA'):
            tokens.append(Token(kind, value, line_num))

        elif kind == 'NEWLINE':
            line_num += 1

        elif kind == 'SKIP':
            continue

        elif kind == 'MISMATCH':
            raise RuntimeError(f'Unexpected character {value} at line {line_num}')
        elif kind == 'CHAR_LITERAL':

    # remove quotes
            value = value[1:-1]

            tokens.append(Token('CHAR', value, line_num))

    return tokens

# Test Lexer
if __name__ == "__main__":

    code = """
        for(int i=0;i<=10;i++)
        {
            printf("hello world");
        }    
    """

    tokens = tokenize(code)

    for token in tokens:
        print(token)