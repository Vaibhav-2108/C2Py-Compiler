from ast_nodes import *

class CodeGenerator:

    def __init__(self):
        self.indent_level = 0

    # Indentation helper

    def indent(self):
        return "    " * self.indent_level


    # Main generation function

    def generate(self, node):

        if isinstance(node, Program):

            code = ""

            for stmt in node.statements:
                code += self.generate(stmt) + "\n"

            return code

        # Declaration

        elif isinstance(node, Declaration):

            if node.value is None:
                return f"{self.indent()}{node.identifier} = None"

            value = self.generate(node.value)

            return f"{self.indent()}{node.identifier} = {value}"

        # Assignment

        elif isinstance(node, Assignment):

            value = self.generate(node.value)

            return f"{self.indent()}{node.identifier} = {value}"

        # Increment / Decrement

        elif isinstance(node, Increment):

            if node.operator == "++":
                return f"{self.indent()}{node.identifier} = {node.identifier} + 1"

            elif node.operator == "--":
                return f"{self.indent()}{node.identifier} = {node.identifier} - 1"

        # If Statement

        elif isinstance(node, IfStatement):

            condition = self.generate(node.condition)

            code = f"{self.indent()}if {condition}:\n"

            self.indent_level += 1

            for stmt in node.body:
                code += self.generate(stmt) + "\n"

            self.indent_level -= 1


            # Else block
            if node.else_body:

                code += f"{self.indent()}else:\n"

                self.indent_level += 1

                for stmt in node.else_body:
                    code += self.generate(stmt) + "\n"

                self.indent_level -= 1

            return code.rstrip()

        # While Loop

        elif isinstance(node, WhileLoop):

            condition = self.generate(node.condition)

            code = f"{self.indent()}while {condition}:\n"

            self.indent_level += 1

            for stmt in node.body:
                code += self.generate(stmt) + "\n"

            self.indent_level -= 1

            return code.rstrip()

        # For Loop

        elif isinstance(node, ForLoop):

            var = node.init.identifier
            start = self.generate(node.init.value)

            end = self.generate(node.condition.right)

            code = f"{self.indent()}for {var} in range({start}, {end}):\n"

            self.indent_level += 1

            for stmt in node.body:
                code += self.generate(stmt) + "\n"

            self.indent_level -= 1

            return code.rstrip()

        # Print Statement

        elif isinstance(node, PrintStatement):

    # if no variables → just print string
            if not node.args:
                fmt = node.format_string.strip('"')
                return f'{self.indent()}print("{fmt}")'

    # if single variable → print directly
            if len(node.args) == 1:
                return f'{self.indent()}print({self.generate(node.args[0])})'

    # multiple variables → print all
            args = ", ".join(self.generate(arg) for arg in node.args)
            return f'{self.indent()}print({args})'


        # Binary Operations

        elif isinstance(node, BinaryOp):

            left = self.generate(node.left)
            right = self.generate(node.right)

            return f"{left} {node.operator} {right}"


        # Literals

        elif isinstance(node, Number):
            return str(node.value)

        elif isinstance(node, Identifier):
            return node.name

        elif isinstance(node, String):
            return node.value

        elif isinstance(node, ScanStatement):

            fmt = node.format_specifier
            var = node.variable

            if "%d" in fmt:
                return f"{self.indent()}{var} = int(input())"

            elif "%f" in fmt or "%lf" in fmt:
                return f"{self.indent()}{var} = float(input())"

            elif "%c" in fmt:
                return f"{self.indent()}{var} = input()[0]"

            elif "%s" in fmt:
                return f"{self.indent()}{var} = input()"

            else:
                return f"{self.indent()}{var} = input()"
        elif isinstance(node, Function):

            # if function is main → flatten it
            if node.name == "main":

                code = ""

                for stmt in node.body:
                    code += self.generate(stmt) + "\n"

                return code.rstrip()

            # normal functions
            params = ", ".join(node.params)

            code = f"{self.indent()}def {node.name}({params}):\n"

            self.indent_level += 1

            if not node.body:
                code += self.indent() + "pass\n"
            else:
                for stmt in node.body:
                    code += self.generate(stmt) + "\n"

            self.indent_level -= 1

            return code.rstrip()
        
        elif isinstance(node, ReturnStatement):

            value = self.generate(node.value)

            return f"{self.indent()}return {value}"
        
        elif isinstance(node, FunctionCall):

            args = ", ".join(self.generate(arg) for arg in node.args)

            return f"{node.name}({args})"
        else:
            raise Exception(f"Unknown node type: {type(node)}")
        
        