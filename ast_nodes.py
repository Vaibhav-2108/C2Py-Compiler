# Base AST Node

class ASTNode:
    pass


# Program Node
class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements


# Declaration Node

class Declaration(ASTNode):
    def __init__(self, var_type, identifier, value):
        self.var_type = var_type
        self.identifier = identifier
        self.value = value

# Assignment Node

class Assignment(ASTNode):
    def __init__(self, identifier, value):
        self.identifier = identifier
        self.value = value


# If Statement Node

class IfStatement(ASTNode):
    def __init__(self, condition, body, else_body=None):
        self.condition = condition
        self.body = body
        self.else_body = else_body

# While Loop Node

class WhileLoop(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


# For Loop Node

class ForLoop(ASTNode):
    def __init__(self, init, condition, increment, body):
        self.init = init
        self.condition = condition
        self.increment = increment
        self.body = body


# Print Statement Node

class PrintStatement(ASTNode):
    def __init__(self, format_string, args):
        self.format_string = format_string
        self.args = args
        
# Input Statement
class ScanStatement(ASTNode):
    def __init__(self, format_specifier, variables):
        self.format_specifier = format_specifier
        self.variables = variables


# Binary Operation Node

class BinaryOp(ASTNode):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right


# Number Node

class Number(ASTNode):
    def __init__(self, value):
        self.value = value

# Identifier Node

class Identifier(ASTNode):
    def __init__(self, name):
        self.name = name


# String Node

class String(ASTNode):
    def __init__(self, value):
        self.value = value

class Increment(ASTNode):
    def __init__(self, identifier, operator):
        self.identifier = identifier
        self.operator = operator

class Function(ASTNode):
    def __init__(self, return_type, name, params, body):
        self.return_type = return_type
        self.name = name
        self.params = params
        self.body = body


class ReturnStatement(ASTNode):
    def __init__(self, value):
        self.value = value

class FunctionCall(ASTNode):
    def __init__(self, name, args):
        self.name = name
        self.args = args