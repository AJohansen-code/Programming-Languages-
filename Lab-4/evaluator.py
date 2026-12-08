import sys
from typing import Any, Dict, List, Optional
from lexer import Lexer, LexerError
from parser import ASTNode, ParseError, Parser

if hasattr(sys.stdout, "reconfigure"):
  sys.stdout.reconfigure(encoding="utf-8")

class ShiRuntimeError(Exception):
  def __init__(self, message: str, line: int = 0):
    loc = f" at line {line}" if line else ""
    super().__init__(f"Runtime error{loc}: {message}")
    self.line = line

class Environment:
  """Scoped symbol table with a parent link fir Lab 4 function call frames."""

  def __init__(self, parent: Optional["Environment"] = None):
    self.vaules: Dict[str, Any] = {}
    self.parent: Optional["Environment"] = parent

  def define(self, name: str, value: Any) -> None:
    self.vaules[name] = value

  def assign(self, name: str, value: Any, line: int = 0) -> None:
    if name in self.vaules:
      self.vaules[name] = value
      return
    if self.parent is not None:
      self.parent.assign(name, value, line)
      return
    raise ShiRuntimeError(f"undefined variable '{name}'", line)

  def get(self, name: str, line: int = 0) -> Any:
    if name in self.vaules:
      return self.vaules[name]
    if self.parent is not None:
      return self.parent.get(name, line)
    raise ShiRuntimeError(f"undefined variable '{name}'", line)

  class FunctionValue: 
    """Runtime representation of a user-defined function and its defining enviroment"""

    def __init__(self, name: str, params: List[str], body: ASTNode, closure: Environment):
      self.name = name
      self.params = params
      self.body = body
      self.closure = closure

  def format_value(val: Any) -> str:
    if val is None: 
      return "null"
    if isinstance(val, bool):
      return "true" if val else "false"
    if isinstance(val, list):
      return "[" + ", ".join(Environment.format_value(item) for item in val) + "]"
    return str(val)

  def is_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)

  class Evaluator:
    def __init__(self, env: Optional["Environment"] = None):
      self.env = env if env is not None else Environment()

    def evaluate(self, node: ASTNode) -> Any:
      method_name = f"eval_{node.kind}"
      method = getattr(self, method_name, None)
      if method is None:
        raise ShiRuntimeError(f"unsupported AST node kind: {node.kind}", node.line)
      return method(node)

    # -- Program and Statement Nodes --

    def _eval_Program(self, node: ASTNode) -> None:
      try:
         for stmt in node.children:
             self.evaluate(stmt)
      except ReturnSignal:
        raise ShiRuntimeError("'return' used outside of a function", node.line)

    def _eval_Let(self, node: ASTNode) -> None:
      value = self.evaluate(node.children[0])
      assert node.value is not None
      self.env.define(node.value, value)

    def _eval_Assign(self, node: ASTNode) -> None:
      value = self.evaluate(node.children[0])
      assert node.value is not None
      self.env.assign(node.value, value, node.line)

    def _eval_Print(self, node: ASTNode) -> None:
      value = self.evaluate(node.children[0])
      print(format_value(value))

    def _eval_ExprStmt(self, node: ASTNode) -> Any:
      return self.evaluate(node.children[0])

    def _eval_Block(self, node: ASTNode) -> None:
      for stmt in node.children:
        self.evaluate(stmt)

    # ---Control Flow---
    
    def _eval_If(self, node: ASTNode) -> None:
      condition = self.evaluate(node.children[0])
      if not isinstance(condition, bool):
         raise ShiRuntimeError("condition in 'if' must evaluate to a boolean", node.line)
      if condition:
        self.evaluate(node.children[1])
      elif len(node.children) > 2:
        self.evaluate(node.children[2])

     def _eval_While(self, node: ASTNode) -> None:
       while True:
         condition = self.evaluate(node.children[0])
         if not isinstance(condition, bool):
           raise ShiRuntimeError("condition in 'while' must evaluate to a boolean", node.line)
           if not condition:
             break
             self.evaluate(node.children[1])
    
    # ---Function and Calls---
    def _eval_FunDecl(self, node: ASTNode) -> None:
      assert node.value is not None
      params_node = node.children[0]
      body_node = node.children[1]
      param_names = [p.value for p in params_node.children if p.value is not None]
      fn_val = FunctionValue(node.value, param_names, body_node, self.env)
      self.env.define(node.value, fn_val)
      # Store the function declaration node itself in the environment for later invocation
  
    def _eval_Return(self, node: ASTNode) -> None:
      value = self.evaluate(node.children[0]) if node.children else None
      raise ReturnSignal(value)

    def _eval_Call(self, node: ASTNode) -> Any:
      callee = self.evaluate(node.children[0])
      if not isinstance(callee, FunctionValue):
        raise ShiRuntimeError(f"cannot call non-function value '{format_value(callee)}'", node.line)

      args = [self.evaluate(arg_node) for arg_node in node.children[1:]]
      if len(args) != len(callee.params):
        noun = "argument" if len(callee.params) == 1 else "arguments"
        raise ShiRuntimeError(f"function '{callee.name}' expected {len(callee.params)} {noun}, got {len(args)}'", node.line)

      call_env = Enviorment(parent=callee.closure)
      for param_name, arg_val in zip(callee.params, args):
        call_env.define(param_name, arg_val)
         
      previous_env = self.env
      self.env = call_env
      try:
        self.evaluate(callee.body)
      except ReturnSignal as ret:
          return ret.value
      except RecursionError:
          raise ShiRuntimeError(f"maximum recursion depth exceeded in '{callee.name}'", node.line)
      finally:
        self.env = previous_env

      return None
    # -- Expression Nodes --

    def _eval_Int(self, node: ASTNode) -> int:
      assert node.value is not None
      return int(node.value)

    def _eval_Float(self, node: ASTNode) -> float:
      assert node.value is not None
      return float(node.value)

    def _eval_String(self, node: ASTNode) -> str:
      assert node.value is not None
      raw = node.value[1:-1]
      out: List[str] = []
      i = 0
      escape_map = {"n": "\n", "r": "\r", "t": "\t", "/": "/", '"': '"', "\\": "\\"} 
      while i < len(raw):
        if raw[i] == "\\" and i + 1 < len(raw):
            out.append(escape_map.get(raw[i + 1], raw[i + 1]))
            i += 2
        else:
            out.append(raw[i])
            i += 1
      return "".join(out)

    def _eval_Bool(self, node: ASTNode) -> bool:
      return node.value == "true"

    def _eval_Var(self, node: ASTNode) -> Any:
      assert node.value is not None
      return self.env.get(node.value, node.line)

    def _eval_Array(self, node: ASTNode) -> List[Any]:
      return [self.evaluate(elem) for elem in node.children]

    def _eval_Index(self, node: ASTNode) -> Any:
      target = self.evaluate(node.children[0])
      index = self.evaluate(node.children[1])
      if not isinstance(target, list):
          raise ShiRuntimeError("indexing requires an array", node.line)
      if not isinstance(index, int) or isinstance(index, bool):
          raise ShiRuntimeError("array index must be an integer", node.line)
      if index < 0 or index >= len(target):
          raise ShiRuntimeError(f"array index {index} out of bounds", node.line)
      return target[index]

    def _eval_UnaryOp(self, node: ASTNode) -> Any:
      operand = self.evaluate(node.children[0])
      op = node.value
      if op == "-":
        if not is_number(operand):
          raise ShiRuntimeError("unary '-' requires a numeric operand", node.line)
        return -operand
      if op == "!":
        if not isinstance(operand, bool):
          raise ShiRuntimeError("unary '!' requires a boolean operand", node.line)
        return not operand
      raise ShiRuntimeError(f"unknown unary operator '{op}'", node.line)

    def _eval_BinOp(self, node: ASTNode) -> Any:
      op = node.value
      if op == "&&":
        left = self.evaluate(node.children[0])
        if not isinstance(left, bool):
          raise ShiRuntimeError("operator '&&' requires boolean operands", node.line)
        if not left:
          return False
        right = self.evaluate(node.children[1])
        if not isinstance(right, bool):
          raise ShiRuntimeError("operator '&&' requires boolean operands", node.line)
        return right

      if op == "||":
        left = self.evaluate(node.children[0])
        if not isinstance(left, bool):
          raise ShiRuntimeError("operator '||' requires boolean operands", node.line)
        if left:
          return True
        right = self.evaluate(node.children[1])
        if not isinstance(right, bool):
          raise ShiRuntimeError("operator '||' requires boolean operands", node.line)
        return right

      left = self.evaluate(node.children[0])
      right = self.evaluate(node.children[1])

      if op == "+":
        if Environment.is_number(left) and Environment.is_number(right):
          return left + right
        if isinstance(left, str) and isinstance(right, str):
          return left + right
        raise ShiRuntimeError("operator '+' requires two numbers or two strings", node.line)

      if op in ("-", "*", "/", "%"):
        if not (Environment.is_number(left) and Environment.is_number(right)):
          raise ShiRuntimeError(f"operator '{op}' requires numeric operands", node.line)
        if op == "-":
          return left - right
        if op == "*":
          return left * right
        if op == "/":
          if right == 0:
            raise ShiRuntimeError("division by zero", node.line)
          return left / right
        if op == "%":
          if right == 0:
            raise ShiRuntimeError("division by zero", node.line)
          return left % right

      if op in ("<", "<=", ">", ">="):
        if not (Environment.is_number(left) and Environment.is_number(right)):
          raise ShiRuntimeError(f"operator '{op}' requires numeric operands", node.line)
        if op == "<":
          return left < right
        if op == "<=":
          return left <= right
        if op == ">":
          return left > right
        if op == ">=":
          return left >= right

      if op == "==":
        if type(left) is not type(right) and not (Environment.is_number(left) and Environment.is_number(right)):
          return False
        return left == right

      if op == "!=":
        if type(left) is not type(right) and not (Environment.is_number(left) and Environment.is_number(right)):
          return True
        return left != right

      raise ShiRuntimeError(f"unknown binary operator '{op}'", node.line)


if __name__ == "__main__":
  if len(sys.argv) < 2:
    print("Usage: python evaluator.py <source_file> [--ast | --tokens]", file=sys.stderr)
    sys.exit(1)

  filepath = sys.argv[1]
  flags = set(sys.argv[2:])

  with open(filepath, "r", encoding="utf-8") as f:
    source_code = f.read()

  try:
    tokens = Lexer(source_code).tokenize()
    if "--tokens" in flags:
      for tok in tokens:
        print(tok)
      sys.exit(0)

    tree = Parser(tokens).parse()
    if "--ast" in flags:
      print(tree.format_tree())
      sys.exit(0)

    Evaluator().evaluate(tree)
  except (LexerError, ParseError, ShiRuntimeError) as err:
    print(err)
    sys.exit(1)
