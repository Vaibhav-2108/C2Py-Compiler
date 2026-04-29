from ast_nodes import *

class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = tokens[self.pos] if tokens else None

    # ---------------- Utility ----------------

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

    # ---------------- Program ----------------

    def parse(self):
        statements = []

        while self.current_token is not None:
            stmt = self.parse_statement()

            if isinstance(stmt, list):
                statements.extend(stmt)
            else:
                statements.append(stmt)

        return Program(statements)

    # ---------------- Statements ----------------

    def parse_statement(self):

        token_type = self.current_token.type

        if token_type in ("INT","FLOAT","DOUBLE","CHAR"):

            # function check
            if self.peek() and self.tokens[self.pos + 2].type == "LPAREN":
                return self.parse_function()

            return self.parse_declaration()

        elif token_type == "IDENTIFIER":

            next_token = self.peek()

            if next_token and next_token.type in ("INCREMENT", "DECREMENT"):
                return self.parse_increment()

            elif next_token and next_token.type == "ASSIGN":
                return self.parse_assignment()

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

    # ---------------- Declarations ----------------

    def parse_declaration(self):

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

            if self.current_token.type == "COMMA":
                self.advance()
                continue

            break

        self.expect("SEMICOLON")
        return declarations

    # ---------------- Functions ----------------

    def parse_function(self):

        return_type = self.current_token.value
        self.advance()

        name = self.expect("IDENTIFIER")
        self.expect("LPAREN")

        params = []

        if self.current_token.type != "RPAREN":
            while True:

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

    # ---------------- Assignment ----------------

    def parse_assignment(self):
        identifier = self.expect("IDENTIFIER")
        self.expect("ASSIGN")
        value = self.parse_expression()
        self.expect("SEMICOLON")
        return Assignment(identifier, value)

    # ---------------- Increment ----------------

    def parse_increment(self):
        identifier = self.expect("IDENTIFIER")

        if self.current_token.type == "INCREMENT":
            self.advance()
            op = "++"
        elif self.current_token.type == "DECREMENT":
            self.advance()
            op = "--"
        else:
            raise SyntaxError("Expected ++ or --")

        self.expect("SEMICOLON")
        return Increment(identifier, op)

    # ---------------- If ----------------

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

    # ---------------- While ----------------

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

    # ---------------- For ----------------

    def parse_for(self):

        self.expect("FOR")
        self.expect("LPAREN")

        # INIT
        if self.current_token.type in ("INT","FLOAT","DOUBLE","CHAR"):
            init = self.parse_for_declaration()
        else:
            identifier = self.expect("IDENTIFIER")
            self.expect("ASSIGN")
            value = self.parse_expression()
            init = Assignment(identifier, value)

        self.expect("SEMICOLON")   # FIRST ;

        # CONDITION
        condition = self.parse_expression()
        self.expect("SEMICOLON")   # SECOND ;

        # INCREMENT
        increment = self.parse_for_increment()

        self.expect("RPAREN")
        self.expect("LBRACE")

        body = []
        while self.current_token.type != "RBRACE":
            body.append(self.parse_statement())

        self.expect("RBRACE")

        return ForLoop(init, condition, increment, body)

    # ---------------- Print ----------------

    def parse_print(self):

        self.expect("PRINTF")
        self.expect("LPAREN")

        format_string = self.expect("STRING")

        args = []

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

    # ---------------- Scan ----------------

    def parse_scanf(self):

        self.expect("SCANF")
        self.expect("LPAREN")

        format_string = self.expect("STRING")

        args = []

        # handle multiple variables
        while self.current_token.type == "COMMA":
            self.advance()

            #    skip '&'
            if self.current_token.type == "AMP":
                self.advance()

            identifier = self.expect("IDENTIFIER")
            args.append(identifier)

        self.expect("RPAREN")
        self.expect("SEMICOLON")

        return ScanStatement(format_string, args)

    #NEW: OPERATOR PRECEDENCE IMPLEMENTATION

    # Highest level → comparisons
    def parse_expression(self):
        return self.parse_or()
    
    def parse_or(self):
        left = self.parse_and()

        while self.current_token and self.current_token.type == "OR":
            self.advance()
            right = self.parse_and()
            left = BinaryOp(left, "or", right)

        return left
    
    def parse_and(self):
        left = self.parse_comparison()

        while self.current_token and self.current_token.type == "AND":
            self.advance()
            right = self.parse_comparison()
            left = BinaryOp(left, "and", right)

        return left
    
    def parse_comparison(self):
        left = self.parse_additive()

        while (
            self.current_token 
            and self.current_token.type in ("GT","LT","GE","LE","EQ")
        ):
            operator = self.current_token.value
            self.advance()
            right = self.parse_additive()
            left = BinaryOp(left, operator, right)

        return left

    # + and -
    def parse_additive(self):
        left = self.parse_term()

        while self.current_token and self.current_token.type in ("PLUS","MINUS"):
            operator = self.current_token.value
            self.advance()
            right = self.parse_term()
            left = BinaryOp(left, operator, right)

        return left

    # * and /
    def parse_term(self):
        left = self.parse_factor()

        while self.current_token and self.current_token.type in ("MUL","DIV"):
            operator = self.current_token.value
            self.advance()
            right = self.parse_factor()
            left = BinaryOp(left, operator, right)

        return left

    # numbers, variables, parentheses
    def parse_factor(self):
        token = self.current_token

        if token.type == "LPAREN":
            self.advance()
            expr = self.parse_expression()
            self.expect("RPAREN")
            return expr

        elif token.type == "NUMBER":
            self.advance()
            return Number(token.value)

        elif token.type == "IDENTIFIER":
            name = token.value
            self.advance()

            if self.current_token and self.current_token.type == "LPAREN":
                self.advance()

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

    # for loop increment
    def parse_for_increment(self):

        identifier = self.expect("IDENTIFIER")

        #Case 1: eg.i++ or i--
        if self.current_token.type in ("INCREMENT", "DECREMENT"):
            operator = self.current_token.value
            self.advance()
            return Increment(identifier, operator)

        #Case 2: eg.i = i + 2 OR i = i - 2
        elif self.current_token.type == "ASSIGN":
            self.advance()

            left = self.expect("IDENTIFIER")

            if left != identifier:
                raise SyntaxError("Invalid increment format")

        # operator (+ or -)
            if self.current_token.type not in ("PLUS", "MINUS"):
                raise SyntaxError("Expected + or - in increment")

            operator = self.current_token.value
            self.advance()

            value = self.parse_factor()

            return Assignment(
            identifier,
            BinaryOp(Identifier(identifier), operator, value)
            )

        else:
            raise SyntaxError("Invalid for loop increment")
        
    def parse_for_declaration(self):

        var_type = self.current_token.value
        self.advance()

        identifier = self.expect("IDENTIFIER")

        value = None

        if self.current_token.type == "ASSIGN":
            self.advance()
            value = self.parse_expression()

        #DO NOT consume semicolon here
        return Declaration(var_type, identifier, value)