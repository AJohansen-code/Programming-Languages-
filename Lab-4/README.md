# Lab 4 - ShiCode Interpreter

## Language name and summary
The name of the language is ShiCode, the reason for the name is an homage to a well used username used throughout days being online (i.e. ShyBot), I wanted the language to have a bit of a personal touch. ShiCode is a dynamic, expression oriented language with a familiar C-style braces and semicolons, lexical scoping with closures, conditionals (`if`/`else`), `while` loops, arrays, anduser-defined functions (`fun`/`return`). Lab 4 completes the end-to-end execution pipeline (`source text -> tokens -> AST -> run`).

## EBNF (or link to GRAMMAR.md)
(https://github.com/AJohansen-code/Programming-Languages-/blob/main/Lab-2/GRAMMAR)

## Environment
* *OS:* Windows 11
* *Language and verison type :* Python 3.11+
* *Dependencies:* Python Standard Library only (`enum`, `typing`, `sys`, `os`, `glob`, `subprocess`). No external packages or virtual environment setup required.

## Changes since Lab 3
* **Built out control flow (`if/else`and`while`):** Swapped out the placeholder deferral errors from Lab 3 for actual runtime evaluation of conditionals and loops.
* **Got functions, calls, and `return` working:** Declarations using `fun` now bind a `FunctionValue`(tracking parameters, the body AST, and the captured closure environment). Calling a function evaluates args in the caller's space, spins up a child `Environment`, binds parameters locally, runs the body, handles `return` via `ReturnSignal`, and restores the caller's setup when done.
* **Added recursion depth protection:** Catches host `RecursionError` exceptions under the hood and outputs a clean `Runtime error: maximum recursion depth exceeded` message.
* **Added Week 14 demo programs (`examples/`):** Added `examples/fibonacci.shi` and `examples/grade_summary.shi` to showcase the language live.
* **No lexer or parser grammar changes:** Kept the lexer, parser, and the grammar the same as from Lab 2 and 3.

## Name, scopes, and functions
* **Binding (`let x = expr;`):** Evaluates `expr` and binds `x` in the current `Environment` frame (`env.define`), shadowing any outer variable with the same name without modifying it.
* **Reassignment (`x = expr;`):** Walks outward along `parent` environment links to locate where `x` was bound and updates it in place. Assigning to an unbound name raises `Runtime error: undefined variable 'x'`.
* **Lookup (`x`):** Searches the current `Environment` first, then walks outward through `parent` frames to the global scope.
* **Per-call scope & closures:** Each function definition captures its defining environment (`closure`). When called, a fresh child `Environment(parent=callee.closure)` is created for parameters and local `let` bindings, then discarded when the function returns. Nested functions can read and update variables in enclosing lexical scopes.
* **Return values:** Functions return values explicitly via `return <expr>;`. Reaching the end of a function body without `return` (or executing bare `return;`) returns `null`.

## Control
* **Truthiness:** Strict booleans only. Both `if (cond)` and `while (cond)` require `cond` to evaluate to `true` or `false`. Non-boolean conditions raise `Runtime error: condition in 'if' must evaluate to a boolean` (or `'while'`).
* **Repetition:** ShiCode supports **both** `while` loops (re-evaluating the condition on every iteration) and **recursive functions** (demonstrated in `tests/05_recursion.input.txt` and `examples/fibonacci.shi`). Python's host call stack limits recursion to ~1,000 nested frames; exceeding this raises `Runtime error: maximum recursion depth exceeded`.

## Print
`print <expr>;` evaluates one expression and writes its formatted value followed by a newline (`\n`) to `stdout`:
* **Numbers:** Standard decimal formatting (`120`, `6.0`). Division (`/`) always produces a float.
* **Booleans:** Lowercase `true` or `false`.
* **Strings:** Raw text without surrounding quotes, with escape sequences (`\n`, `\t`, `\r`, `\"`, `\\`, `\/`) resolved.
* **Arrays & Null:** Arrays print as `[a, b, c]`; empty return values print as `null`.

## Runtime errors
All runtime errors print a single descriptive message (`Runtime error: <reason>`) and exit cleanly with status code `1`:
* **Undefined variable:** `Runtime error: undefined variable '<name>'`
* **Division / modulo by zero:** `Runtime error: division by zero`
* **Bad argument count (arity):** `Runtime error: function '<name>' expected <N> arguments, got <M>`
* **Non-callable target:** `Runtime error: cannot call non-function value '<val>'`
* **Non-boolean condition:** `Runtime error: condition in 'if' must evaluate to a boolean`
* **Type mismatch:** `Runtime error: operator '+' requires two numbers or two strings`
* **Excessive recursion:** `Runtime error: maximum recursion depth exceeded in '<name>'`


## AI / assistance
Through out this lab project I had Gemini and the Chat function in VSC. There used to help fix errors within the code (i.e. misspelling, improper placements, or random characters accidently typed in), suggested fixes, and running a test to check if the code functions properly. It was also used to help generate the test pairs for all 14 of the grammar test to make sure they functioned correctly and tested the code with no issues. The VSC chat function also caught an error in my parser file as it wasn't syncing correctly causing major issues when running test. 

 ## Run
 ### Rub a program File
```bash
python evaluator.py examples/fibonacci.shi
