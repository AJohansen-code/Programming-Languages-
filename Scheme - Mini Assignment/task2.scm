;; average: Computes the arithmetic mean of a non-empty list of numbers.
;; Empty-list behavior: Returns 0 if `scores` is empty ('()) to avoid division by zero.

;; passing: Return a lst of scores greater than or equal to 60

;; curve: Adds 5 points to each score, capping the maximum possiable score at 100.

;; report: Composes curve -> passing -> average to find the mean of passing
;; scores after applying the curve.
;; Empty-list behavior: Returns 0 if the input list is empty or if no scores
;; pass after curving (delegated to `average`).
