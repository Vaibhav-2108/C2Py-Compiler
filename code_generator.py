from ast_nodes import *

class CodeGenerator:

    def __init__(self):
        self.indent_level = 0

        #Operator precedence map
        self.PRECEDENCE = {
            "or": 0,
            "and": 1,
            "==": 2,
            ">": 2,
            "<": 2,
            ">=": 2,
            "<=": 2,
            "+": 3,
            "-": 3,
            "*": 4,
            "/": 4
        }

    # Indentation helper
    def indent(self):
        return "    " * self.indent_level

    # ---------------- MAIN GENERATOR ----------------

    def generate(self, node):

        if isinstance(node, Program):

            code = ""
            for stmt in node.statements:
                code += self.generate(stmt) + "\n"

            return code

        # ---------------- Declaration ----------------

        elif isinstance(node, Declaration):

            if node.value is None:
                return f"{self.indent()}{node.identifier} = None"

            value = self.generate(node.value)
            return f"{self.indent()}{node.identifier} = {value}"

        # ---------------- Assignment ----------------

        elif isinstance(node, Assignment):

            value = self.generate(node.value)
            return f"{self.indent()}{node.identifier} = {value}"

        # ---------------- Increment ----------------

        elif isinstance(node, Increment):

            if node.operator == "++":
                return f"{self.indent()}{node.identifier} = {node.identifier} + 1"

            elif node.operator == "--":
                return f"{self.indent()}{node.identifier} = {node.identifier} - 1"

        # ---------------- If ----------------

        elif isinstance(node, IfStatement):

            condition = self.generate(node.condition)

            code = f"{self.indent()}if {condition}:\n"

            self.indent_level += 1
            for stmt in node.body:
                code += self.generate(stmt) + "\n"
            self.indent_level -= 1

            if node.else_body:
                code += f"{self.indent()}else:\n"

                self.indent_level += 1
                for stmt in node.else_body:
                    code += self.generate(stmt) + "\n"
                self.indent_level -= 1

            return code.rstrip()

        # ---------------- While ----------------

        elif isinstance(node, WhileLoop):

            condition = self.generate(node.condition)

            code = f"{self.indent()}while {condition}:\n"

            self.indent_level += 1
            for stmt in node.body:
                code += self.generate(stmt) + "\n"
            self.indent_level -= 1

            return code.rstrip()

        # ---------------- For ----------------

        elif isinstance(node, ForLoop):

            var = node.init.identifier
            start = self.generate(node.init.value)

            condition = node.condition
            op = condition.operator
            end = self.generate(condition.right)

    # ---------------- STEP DETECTION ----------------
            step = 1

    # case 1: i++ / i--
            if hasattr(node.increment, "operator") and node.increment.operator == "--":
                step = -1

    # case 2: i = i + 2 / i = i - 2
            elif hasattr(node.increment, "value"):
                expr = node.increment.value

                if isinstance(expr, BinaryOp):
                    val = self.generate(expr.right)

                    if expr.operator == "+":
                        step = val
                    elif expr.operator == "-":
                        step = f"-{val}"

    # ---------------- RANGE NORMALIZATION ----------------

            # forward loop
            if op == "<":
                range_expr = f"range({start}, {end}, {step})"

            elif op == "<=":
                range_expr = f"range({start}, {end} + 1, {step})"

            # reverse loop
            elif op == ">":
                range_expr = f"range({start}, {end}, {step})"

            elif op == ">=":
                range_expr = f"range({start}, {end} - 1, {step})"

            else:
                range_expr = f"range({start}, {end}, {step})"

            code = f"{self.indent()}for {var} in {range_expr}:\n"

            self.indent_level += 1
            for stmt in node.body:
                code += self.generate(stmt) + "\n"
                self.indent_level -= 1

            return code.rstrip()

        # ---------------- Print ----------------

        elif isinstance(node, PrintStatement):

            fmt = node.format_string.strip('"')
            args = node.args

            # no variables → normal print
            if not args:
                return f'{self.indent()}print("{fmt}")'

            # replace format specifiers with {}
            placeholders = ["%d", "%f", "%s", "%c"]
            for ph in placeholders:
                fmt = fmt.replace(ph, "{}")

            # convert args to python expressions
            values = [self.generate(arg) for arg in args]

            # build f-string manually
            parts = fmt.split("{}")

            final_string = ""
            for i in range(len(parts)):
                final_string += parts[i]
                if i < len(values):
                    final_string += "{" + values[i] + "}"

            return f'{self.indent()}print(f"{final_string}")'

        # ---------------- Binary Operation ----------------

        elif isinstance(node, BinaryOp):

            left = self.generate(node.left)
            right = self.generate(node.right)

            # left side
            if isinstance(node.left, BinaryOp):
                if (self.PRECEDENCE[node.left.operator] < self.PRECEDENCE[node.operator]or node.operator == "or"):
                    left = f"({left})"

            # right side
            if isinstance(node.right, BinaryOp):
                if (self.PRECEDENCE[node.right.operator] < self.PRECEDENCE[node.operator]or node.operator == "or"):
                    right = f"({right})"

            return f"{left} {node.operator} {right}"

        # ---------------- Literals ----------------

        elif isinstance(node, Number):
            return str(node.value)

        elif isinstance(node, Identifier):
            return node.name

        elif isinstance(node, String):
            return node.value

        # ---------------- Scan ----------------

        elif isinstance(node, ScanStatement):

            fmt = node.format_specifier
            vars_list = node.variables

            import re
            specs = re.findall(r"%[dfsc]|%lf", fmt)

            # ---------- SINGLE VARIABLE ----------
            if len(vars_list) == 1:

                var = vars_list[0]   # ✅ FIX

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

            # ---------- MULTIPLE VARIABLES ----------
            else:

                vars_str = ", ".join(vars_list)

                if all(spec == "%d" for spec in specs):
                    return f"{self.indent()}{vars_str} = map(int, input().split())"

                code = f"{self.indent()}temp = input().split()\n"

                for i, var in enumerate(vars_list):

                    if specs[i] == "%d":
                        code += f"{self.indent()}{var} = int(temp[{i}])\n"

                    elif specs[i] in ("%f", "%lf"):
                        code += f"{self.indent()}{var} = float(temp[{i}])\n"

                    else:
                        code += f"{self.indent()}{var} = temp[{i}]\n"

                return code.rstrip()

        # ---------------- Function ----------------

        elif isinstance(node, Function):

            if node.name == "main":
                code = ""
                for stmt in node.body:
                    code += self.generate(stmt) + "\n"
                return code.rstrip()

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

        # ---------------- Return ----------------

        elif isinstance(node, ReturnStatement):

            value = self.generate(node.value)
            return f"{self.indent()}return {value}"

        # ---------------- Function Call ----------------

        elif isinstance(node, FunctionCall):

            args = ", ".join(self.generate(arg) for arg in node.args)
            return f"{node.name}({args})"

        else:
            raise Exception(f"Unknown node type: {type(node)}")