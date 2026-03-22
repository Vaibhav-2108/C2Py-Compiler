from ast_nodes import *

class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = tokens[self.pos] if tokens else None


    # Utility Functions

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = None


    def expect(self, token_type):

        if self.current_token and self.current_token.type == token_type:
            value = self.current_token.value
            self.advance()
            return value

        raise SyntaxError(f"Expected {token_type}")


    def peek(self):
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return None

    # Program Parsing

    def parse(self):

        statements = []

        while self.current_token is not None:
            stmt = self.parse_statement()

            if isinstance(stmt, list):
                statements.extend(stmt)
            else:
                statements.append(stmt)

        return Program(statements)


    # Statement Parsing

    def parse_statement(self):

        token_type = self.current_token.type

        if token_type in ("INT","FLOAT","DOUBLE","CHAR"):

    # check if function
            if self.peek() and self.tokens[self.pos + 2].type == "LPAREN":
                return self.parse_function()

            return self.parse_declaration()

        elif token_type == "IDENTIFIER":

            next_token = self.peek()

    # increment/decrement: a++ or a--
            if next_token and next_token.type in ("INCREMENT", "DECREMENT"):
                return self.parse_increment()

    # assignment: a = something
            elif next_token and next_token.type == "ASSIGN":
                return self.parse_assignment()

    # standalone identifier case
            else:
                raise SyntaxError(f"Unexpected token after identifier: {next_token}")
        elif token_type == "IF":
            return self.parse_if()

        elif token_type == "WHILE":
            return self.parse_while()

        elif token_type == "FOR":
            return self.parse_for()

        elif token_type == "PRINTF":
            return self.parse_print()
        
        elif token_type == "SCANF":
            return self.parse_scanf()
        elif token_type == "RETURN":
            return self.parse_return()
        else:
            raise SyntaxError(f"Unexpected token {self.current_token}")


    # Declaration

    def parse_declaration(self):

    # read datatype
        var_type = self.current_token.value
        self.advance()

        declarations = []

        while True:

            identifier = self.expect("IDENTIFIER")

            value = None

            if self.current_token.type == "ASSIGN":
                self.advance()
                value = self.parse_expression()

            declarations.append(Declaration(var_type, identifier, value))

        # check if more variables are declared
            if self.current_token.type == "COMMA":
                self.advance()
                continue

            break

        self.expect("SEMICOLON")

        return declarations

    def parse_function(self):

        return_type = self.current_token.value
        self.advance()

        name = self.expect("IDENTIFIER")

        self.expect("LPAREN")

        params = []

        if self.current_token.type != "RPAREN":

            while True:

                # skip datatype
                if self.current_token.type in ("INT","FLOAT","DOUBLE","CHAR"):
                    self.advance()

                param_name = self.expect("IDENTIFIER")

                params.append(param_name)

                if self.current_token.type == "COMMA":
                    self.advance()
                else:
                    break

        self.expect("RPAREN")
        self.expect("LBRACE")

        body = []

        while self.current_token.type != "RBRACE":
            stmt = self.parse_statement()

            if isinstance(stmt, list):
                body.extend(stmt)
            else:
                body.append(stmt)

        self.expect("RBRACE")

        return Function(return_type, name, params, body)
    
    def parse_return(self):

        self.expect("RETURN")

        value = self.parse_expression()

        self.expect("SEMICOLON")

        return ReturnStatement(value)
    # Assignment

    def parse_assignment(self):

        identifier = self.expect("IDENTIFIER")

        self.expect("ASSIGN")

        value = self.parse_expression()

        self.expect("SEMICOLON")

        return Assignment(identifier, value)


    # Increment / Decrement

    def parse_increment(self):

        identifier = self.expect("IDENTIFIER")

        if self.current_token.type == "INCREMENT":
            self.advance()

        elif self.current_token.type == "DECREMENT":
            self.advance()

        else:
            raise SyntaxError("Expected ++ or --")

        self.expect("SEMICOLON")

        return Increment(identifier, self.tokens[self.pos-2].value)


    # If Statement with Else

    def parse_if(self):

        self.expect("IF")

        self.expect("LPAREN")

        condition = self.parse_expression()

        self.expect("RPAREN")

        self.expect("LBRACE")

        body = []

        while self.current_token.type != "RBRACE":
            body.append(self.parse_statement())

        self.expect("RBRACE")

        else_body = None

        if self.current_token and self.current_token.type == "ELSE":

            self.expect("ELSE")
            self.expect("LBRACE")

            else_body = []

            while self.current_token.type != "RBRACE":
                else_body.append(self.parse_statement())

            self.expect("RBRACE")

        return IfStatement(condition, body, else_body)


    # While Loop

    def parse_while(self):

        self.expect("WHILE")

        self.expect("LPAREN")

        condition = self.parse_expression()

        self.expect("RPAREN")

        self.expect("LBRACE")

        body = []

        while self.current_token.type != "RBRACE":
            body.append(self.parse_statement())

        self.expect("RBRACE")

        return WhileLoop(condition, body)


    # For Loop

    def parse_for(self):

        self.expect("FOR")

        self.expect("LPAREN")

        init = self.parse_assignment()

        condition = self.parse_expression()

        self.expect("SEMICOLON")

        increment = self.parse_for_increment()

        self.expect("RPAREN")

        self.expect("LBRACE")

        body = []

        while self.current_token.type != "RBRACE":
            body.append(self.parse_statement())

        self.expect("RBRACE")

        return ForLoop(init, condition, increment, body)


    # Print Statement

    def parse_print(self):

        self.expect("PRINTF")
        self.expect("LPAREN")

        format_string = self.expect("STRING")

        args = []

    # check if more arguments exist
        if self.current_token.type == "COMMA":
            self.advance()

            while True:
                args.append(self.parse_expression())

                if self.current_token.type == "COMMA":
                    self.advance()
                else:
                    break

        self.expect("RPAREN")
        self.expect("SEMICOLON")

        return PrintStatement(format_string, args)
    
    def parse_scanf(self):

        self.expect("SCANF")
        self.expect("LPAREN")

        format_string = self.expect("STRING")

        self.expect("COMMA")

        # skip '&'
        if self.current_token.value == "&":
            self.advance()

        variable = self.expect("IDENTIFIER")

        self.expect("RPAREN")
        self.expect("SEMICOLON")

        return ScanStatement(format_string, variable)

    # Expression Parsing
    def parse_expression(self):

        left = self.parse_term()

        while self.current_token and self.current_token.type in ("PLUS","MINUS","GT","LT","EQ"):

            operator = self.current_token.value

            self.advance()

            right = self.parse_term()

            left = BinaryOp(left, operator, right)

        return left


    # Term Parsing

    def parse_term(self):

        token = self.current_token
        if token.type == "LPAREN":

            self.advance()  # skip '('

            expr = self.parse_expression()

            self.expect("RPAREN")

            return expr

        elif token.type == "NUMBER":

            self.advance()
            return Number(token.value)
        elif token.type == "IDENTIFIER":

            name = token.value
            self.advance()

    # check if function call
            if self.current_token and self.current_token.type == "LPAREN":

                self.advance()  # skip '('

                args = []

                if self.current_token.type != "RPAREN":

                    while True:
                        args.append(self.parse_expression())

                        if self.current_token.type == "COMMA":
                            self.advance()
                        else:
                            break

                self.expect("RPAREN")

                return FunctionCall(name, args)

            return Identifier(name)

        else:
            raise SyntaxError(f"Unexpected token in expression {token}")
        
    def parse_for_increment(self):

        identifier = self.expect("IDENTIFIER")

        if self.current_token.type == "INCREMENT":
            self.advance()
            return Increment(identifier, "++")

        elif self.current_token.type == "DECREMENT":
            self.advance()
            return Increment(identifier, "--")

        else:
            raise SyntaxError("Expected ++ or -- in for loop")