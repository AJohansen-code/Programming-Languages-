# Go Mini Assignment
 
## How to run
go run main.go
 
## Timing
- Sequential elapsed: 22.1017828s
- Concurrent elapsed: 1.1818059s
- Page count (sequential): 181
- Page count (concurrent): 181
 
## Reflection
1. What surprised you about Go?
   - Having the concurrency intergraded into the main core of the language without the need of having any extra libraries, which allows the language to run functions very simple and quick. However, Go doesn't protect shared memory automatically. In fact if the `sync.Mutex` is not in the standard map, it will cause the program to crash instead of just corrupting the data. Which is scary if you didn't know that before hand, its best to make sure to sync the program before using the maps.
       
3. Which Sebesta criterion (readability, writability, reliability, cost) does it favor, and what does it give up?
   - **Favors: Readability and Writability** Especially when the language has to deal with the concurrent code. Go routines look like regular function calls, which help avoid the annoying complex callback chains and that the `gofmt` helps keep the language formatted clean and consistent. 
     
   - **Gives-up: Reliability**. Do to it being easy to read and write Go, it unfortunately is not reliably in the safety department for concurrency. Unlike Rust, Go doesn't catch data races at the compile time, which it then has to relies on the runtime mutexes to catch it (which is really annoy if you are not paying attention).     
   
5. Where did the speedup come from? What still has to be synchronized?
   - The reason for Go being fast is due to being able to compile directly to the machine code without the need of a JMV (Java Virtual Machien ) or an interpreter warm up phase. Also, Go's compliers exports direct dependence into object files, which then allows it to skip the transitive parsing.
   - **What needs sync:**
     1. *Shared state (`visited` & `bestDepth` maps):* Guarded with a `sync.Mutex` so checking/updating values happens cleanly without map conflicts.
     2. *Knowing when it's done:* Synced up with a `sync.WaitGroup` so `main()` holds off until all spawned goroutines wrap up.
     3. *Request throttling:* Limited using a buffered channel semaphore (`sem`) so the crawler doesn't overload open sockets.
 
## AI / assistance
I used the chat function in VSC and Gemini. The chat function help fixing spelling error and also caught me using wrong syntax, making sure I was able to run the code with no issues. Also I made sure to run my code in Gemini to be sure it didn't have any issues, helping me understand Go a bit more like the structure in the `sync.WaitGroup` and `sync.Mutex`. After doing my last test runs it caught a bug in the `c.mu.Lock()` this was causing the output to be stuck after depth 1 and after its suggested fix was able to kick it back to normal with no issues.  
