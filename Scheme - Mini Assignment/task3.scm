;; sum-from-to: Tail-recursive sum of integers from lo to hi inclusive.
(define (sum-from-to lo hi)
  (define (loop current acc)
    (if (> current hi)
        acc
        (loop (+ current 1) (+ acc current))))
  (loop lo 0))

;; countdown: Tail-recursive list counting down from n to 1.
;; Builds from 1 up to n using `cons` so the accumulator naturally ends in
;; descending order '(n ... 1). Returns '() when n < 1.
(define (countdown n)
  (define (loop current acc)
    (if (> current n)
        acc
        (loop (+ current 1) (cons current acc))))
  (if (< n 1)
      '()
      (loop 1 '())))

;; --- Demos ---
(display "sum-from-to 1 5: ")
(display (sum-from-to 1 5))
(newline)

(display "sum-from-to 3 3: ")
(display (sum-from-to 3 3))
(newline)

(display "sum-from-to 5 2 (empty range): ")
(display (sum-from-to 5 2))
(newline)

(display "countdown 4: ")
(display (countdown 4))
(newline)

(display "countdown 0: ")
(display (countdown 0))
(newline)