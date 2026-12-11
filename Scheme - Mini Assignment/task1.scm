(use-modules (srfi srfi-1))

#|
  Task 1 — Expression Breakdown & Evaluation

  1. (display (* (+ 1 2) (- 8 3)))
     - Evaluates using prefix notation from the inside out: (+ 1 2) yields 3 and
       (- 8 3) yields 5. Those results are passed to *, producing 15, which
       `display` prints to standard output.

  2. (display (map (lambda (x) (* x 2)) '(1 2 3)))
     - Creates an anonymous function (lambda) that doubles its input and applies
       it via `map` to every element in the quoted literal list '(1 2 3),
       returning and printing the new list (2 4 6).

  3. (display (filter odd? '(1 2 3 4 5)))
     - Uses the higher-order function `filter` with the built-in predicate `odd?`
       to keep only elements of '(1 2 3 4 5) that return #t, printing (1 3 5).

  4. (display (fold - 0 '(1 2 3)))
     - Performs a left fold over '(1 2 3) starting with an initial accumulator
       of 0. In SRFI-1, `fold` invokes the procedure as (proc element accumulator),
       evaluating (- 3 (- 2 (- 1 0))) -> (- 3 (- 2 1)) -> (- 3 1) -> 2.

  5. (display ((lambda (f) (f 3)) (lambda (x) (* x x))))
     - Demonstrates first-class functions: the outer lambda expects a function `f`
       and applies it to 3. The inner lambda (squaring x) is passed as `f`, so
       ((lambda (x) (* x x)) 3) evaluates to 9 and prints 9.

  * Each (newline) call outputs a line break after its preceding `display` call
    so each result appears on its own line.
|#

(display (* (+ 1 2) (- 8 3)))
(newline)
(display (map (lambda (x) (* x 2)) '(1 2 3)))
(newline)
(display (filter odd? '(1 2 3 4 5)))
(newline)
(display (fold - 0 '(1 2 3)))
(newline)
(display ((lambda (f) (f 3)) (lambda (x) (* x x))))
(newline)