import sys
from typing import Any, Dict, List, Optional
from lexer import Lexer, LexerError
from parser import ASTNode, ParseError, Parser

if hasattr(sys.stdout, "reconfigure"):
  sys.stdout.reconfigure(encoding="utf-8")

class ShiRuntime(Exception):
  def __init__(self, message: str, line: int = 0):
    loc = f" at line {line}" if line else ""
    super().__init__(f"Runtime error{loc}: {message}")
    self.line = line

class Enviroment:
  """Scoped symbol table with a parent link fir Lab 4 function call frames."""

  def __init__
