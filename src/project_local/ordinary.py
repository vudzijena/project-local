"""Ordinary lane: plain arithmetic answered by normal code. No AI model, network or file access.

Reuses Python's standard-library parser (ast); no eval/exec and no new dependency.
Allowed: numbers, + - * / // % **, unary + -, parentheses. Date-shaped input such as 2026-11-17 is refused unless it starts with "calc ".
Limits: 200 characters, exponent <= 100,
result magnitude <= 1e15. Anything else is refused with a clear reason.
"""
import ast
import operator
import re

from .app import Blocked

LIMIT = 200
MAX_EXPONENT = 100
MAX_MAGNITUDE = 1e15
LABEL = "CALCULATED (ordinary code, no AI): "
_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _fail(code):
    raise Blocked(code, code=code)


def _value(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _UNARY[type(node.op)](_value(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        left, right = _value(node.left), _value(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            _fail("CALC_EXPONENT_TOO_LARGE")
        try:
            result = _BIN[type(node.op)](left, right)
        except ZeroDivisionError:
            _fail("CALC_DIVISION_BY_ZERO")
        except ArithmeticError:  # e.g. OverflowError from float powers: refuse, never leave a request unanswered
            _fail("CALC_RESULT_OUT_OF_RANGE")
        if isinstance(result, complex) or abs(result) > MAX_MAGNITUDE:
            _fail("CALC_RESULT_OUT_OF_RANGE")
        return result
    _fail("CALC_NOT_PLAIN_ARITHMETIC")


def calculate(text):
    expression = text.strip()
    explicit = expression.lower().startswith("calc ")
    if explicit:
        expression = expression[5:].strip()
    if not expression or len(expression) > LIMIT:
        _fail("CALC_INPUT_LIMIT")
    if not explicit and re.fullmatch(r"\d{1,4}\s*[-/.]\s*\d{1,2}\s*[-/.]\s*\d{1,4}", expression):
        _fail("CALC_LOOKS_LIKE_A_DATE")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError:
        _fail("CALC_NOT_PLAIN_ARITHMETIC")
    result = _value(tree.body)
    if isinstance(result, float) and result.is_integer():
        result = int(result)
    if isinstance(result, float):
        result = round(result, 10)
    return LABEL + expression + " = " + str(result)
