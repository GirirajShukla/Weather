import math
import ast
import operator
 
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}
 
mode = "deg"

def _to_rad(x):
    return math.radians(x) if mode == "deg" else x

def _from_rad(x):
    return math.degrees(x) if mode == "deg" else x

FUNCTIONS = {
    "sin": lambda x: math.sin(_to_rad(x)),
    "cos": lambda x: math.cos(_to_rad(x)),
    "tan": lambda x: math.tan(_to_rad(x)),
    "asin": lambda x: _from_rad(math.asin(x)),
    "acos": lambda x: _from_rad(math.acos(x)),
    "atan": lambda x: _from_rad(math.atan(x)),
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "log": math.log10,      
    "ln": math.log,         
    "sqrt": math.sqrt,
    "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
    "exp": math.exp,
    "abs": abs,
    "fact": math.factorial,
    "floor": math.floor,
    "ceil": math.ceil,
    "round": round,
    "deg": math.degrees,
    "rad": math.radians,
}

CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}


def evaluate(node):
    """Recursively and safely evaluate an AST node."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Invalid constant")

    if isinstance(node, ast.BinOp):
        op = OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError("Unsupported operator")
        return op(evaluate(node.left), evaluate(node.right))

    if isinstance(node, ast.UnaryOp):
        op = OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError("Unsupported operator")
        return op(evaluate(node.operand))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            raise ValueError("Unknown function")
        args = [evaluate(arg) for arg in node.args]
        return FUNCTIONS[node.func.id](*args)

    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise ValueError(f"Unknown name: {node.id}")

    raise ValueError("Invalid expression")


def calculate(expression):
    expression = expression.replace("^", "**").replace("×", "*").replace("÷", "/")
    tree = ast.parse(expression, mode="eval")
    return evaluate(tree.body)


def show_help():
    print("""
Scientific Calculator
---------------------
Operators : + - * / ** (or ^) % //
Functions : sin cos tan asin acos atan sinh cosh tanh
            log (base 10)  ln (natural)  sqrt  cbrt  exp
            abs  fact  floor  ceil  round  deg  rad
Constants : pi  e  tau
Commands  : mode deg | mode rad  -> switch angle mode
            ans                  -> reuse last result
            help                 -> show this message
            quit / exit          -> leave

Examples  : sin(30) + 2^3
            sqrt(16) * fact(5)
            ln(e) + log(1000)
""")


def main():
    global mode
    last_answer = 0
    show_help()

    while True:
        try:
            user_input = input(f"[{mode}] >>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        cmd = user_input.lower()

        if cmd in ("quit", "exit"):
            print("Goodbye!")
            break
        if cmd == "help":
            show_help()
            continue
        if cmd == "mode deg":
            mode = "deg"
            print("Angle mode: degrees")
            continue
        if cmd == "mode rad":
            mode = "rad"
            print("Angle mode: radians")
            continue

     
        user_input = user_input.replace("ans", f"({last_answer})")

        try:
            result = calculate(user_input)
            if isinstance(result, float):
                result = round(result, 10)
            last_answer = result
            print(f"= {result}")
        except ZeroDivisionError:
            print("Error: division by zero")
        except (ValueError, SyntaxError, TypeError, OverflowError) as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    main()