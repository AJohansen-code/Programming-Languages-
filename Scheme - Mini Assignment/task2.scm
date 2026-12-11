(use-modules (srfi srfi-1))

;; average: Computes the arithmetic mean of a non-empty list of numbers.
;; Empty-list behavior: Returns 0 if `scores` is empty ('()) to avoid division by zero.
(define (average scores)
  (if (null? scores)
      0
      (/ (fold + 0 scores) (length scores))))

;; passing: Returns a list of scores greater than or equal to 60.
(define (passing scores)
  (filter (lambda (s) (>= s 60)) scores))

;; curve: Adds 5 points to each score, capping the maximum possible score at 100.
(define (curve scores)
  (map (lambda (s) (min 100 (+ s 5))) scores))

;; report: Composes curve -> passing -> average to find the mean of passing
;; scores after applying the curve.
;; Empty-list behavior: Returns 0 if the input list is empty or if no scores
;; pass after curving (delegated to `average`).
(define (report scores)
  (average (passing (curve scores))))

;; --- Demos ---
(display "Average of (70 80 90): ")
(display (average '(70 80 90)))
(newline)

(display "Passing of (40 60 90): ")
(display (passing '(40 60 90)))
(newline)

(display "Curved (96 95 50): ")
(display (curve '(96 95 50)))
(newline)

(display "Report for (40 55 70 95): ")
(display (report '(40 55 70 95)))
(display " (approx ")
(display (exact->inexact (report '(40 55 70 95))))
(display ")")
(newline)

(display "Report when none pass (30 40 50): ")
(display (report '(30 40 50)))
(newline)