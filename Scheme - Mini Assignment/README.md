# Scheme Mini Assignment
 
## How to run
1. Open the repo in GitHub Codespace
2. Verify Guile is available:
   ```bash
   guile --version
 
## Sample output
1. task1.scm:
15
(2 4 6)
(1 3 5)
2
9

2. task2.scm
Average of (70 80 90): 80
Passing of (40 60 90): (60 90)
Curved (96 95 50): (100 100 55)
Report for (40 55 70 95): 235/3 (approx 78.33333333333333)
Report when none pass (30 40 50): 0

3. task3.scm
 sum-from-to 1 5: 15
sum-from-to 3 3: 3
sum-from-to 5 2 (empty range): 0
countdown 4: (4 3 2 1)
countdown 0: ()

## Reflection
 
1. What surprised you about Scheme / this style of code?
  - This had to be the most frustrating language to learn and set up on my computer as the system kept having issues install/ running. After a while I got it working. It was interesting how compact the data transformations get when you drop mutable variables and loop counters. Passing functions into map, filter, and fold turns messy loops into clean pipelines. One small detail that caught me off guard in Task 1 was SRFI-1 fold passing (element accumulator) instead of (accumulator element).

2. Which Sebesta criterion (readability, writability, reliability, cost) does it favor, and what does it give up?
  - It really pushes for writability and reliability. The simple syntax combined with lambda and higher-order functions lets you write quick, punchy list pipelines, and cutting out mutable loop state saves you from classic off-by-one bugs. On the flip side, readability takes a hit if you aren't used to reading nested parens or inside-out function calls, and performance costs can get tricky with non-tail recursion or constant list allocations.
   
3. How would you write `report` or `sum-from-to` in a language you know, and what would be different?
  - In Python, `report`:
  -  `def report(scores:)`
       `curved_passing = [min(100, s + 5) for s in scores if min(100, s + 5) >= 60]`
       `return sum(curved_passing) / len(curved_passing) if curved_passing else 0`
  - The biggest difference is that Python relies on built-in sequence syntax and iterative summation (or a for loop with a mutable total variable for sum_from_to), whereas Scheme expresses both iteration and data pipelines strictly through recursion, immutable lists, and function composition.
 
## AI / assistance
I used the chat function in VSC and Gemini. The chat function help fixing spelling error and also caught me using wrong syntax, making sure I was able to run the code with no issues. There was a lot of issues getting guile working on my local computer as the CodeSpace was not working. Gemini assisted in helping me install guile on my computer. I even ran my code in Gemini to make sure it was running correctly and there wont be any issue testing each task. 
