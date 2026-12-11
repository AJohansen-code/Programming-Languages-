package main
 
import (
	"fmt"
	"io"
	"net/http"
	"net/url"
	"regexp"
	"sync"
	"time"
)
 
const (
	startURL = "https://quotes.toscrape.com/"
	maxDepth = 3
	maxConcurrency = 15 // prevents the socket from exhusting whil it allows for a high overlap
)
 
var hrefRe = regexp.MustCompile(`(?i)href\s*=\s*"([^"]+)"`)

type Crawler struct {
	mu 		     sync.Mutex
	visited       map[string]struct{}
	bestDepth    map[string]int
	wg           sync.WaitGroup
	sem          chan struct{}
	client       *http.Client
}

func NewCrawler() *Crawler {
		return &Crawler{
			visited :   make(map[string]struct{}),
			bestDepth : make(map[string]int),
			sem:        make(chan struct{}, maxConcurrency),
			client:     &http.Client{Timeout: 10 * time.Second},
		}
}
 
func main() {
	start := time.Now()
	c := NewCrawler()
	
	c.wg.Add(1)
	go c.crawl(startURL, 0)
	c.wg.Wait()
	
	fmt.Printf("pages: %d\n", len(c.visited))
	fmt.Printf("elapsed: %v\n", time.Since(start))
}
 
func (c *Crawler) crawl(raw string, depth int) {
	defer c.wg.Done()
	if depth > maxDepth {
		return
	}
	u, err := url.Parse(raw)
	if err != nil {
		return
	}
	u.Fragment = ""
	key := u.String()

	//important section: this makes sure to check and update the map
	c.mu.Lock()
	if previousDepth, ok := c.bestDepth[key]; ok && previousDepth <= depth {
		c.mu.Unlock() // <-- MUST be here before returning!
		return
	}
	c.visited[key] = struct{}{}
	c.bestDepth[key] = depth
	c.mu.Unlock()
 
	fmt.Printf("depth %d  %s\n", depth, key)
 	c.sem <- struct{}{}
	body, err := c.fetch(key)
	<-c.sem //this is immediatly realse the slot after the fetch is completed 
	if err != nil {
		fmt.Printf("  error: %v\n", err)
		return
	}
 
	if depth == maxDepth {
		return
	}
	for _, link := range linksOn(key, body) {
		c.wg.Add(1)
		go c.crawl(link, depth+1)
	}
}
 
func (c *Crawler) fetch(raw string) (string, error) {
	resp, err := c.client.Get(raw)
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()
	b, err := io.ReadAll(resp.Body)
	if err != nil {
		return "", err
	}
	return string(b), nil
}
 
func linksOn(page string, body string) []string {
	base, err := url.Parse(page)
	if err != nil {
		return nil
	}
	seen := map[string]bool{}
	var out []string
	for _, m := range hrefRe.FindAllStringSubmatch(body, -1) {
		ref, err := url.Parse(m[1])
		if err != nil {
			continue
		}
		abs := base.ResolveReference(ref)
		if abs.Host != base.Host {
			continue
		}
		if abs.Scheme != "http" && abs.Scheme != "https" {
			continue
		}
		abs.Fragment = ""
		s := abs.String()
		if seen[s] {
			continue
		}
		seen[s] = true
		out = append(out, s)
	}
	return out
}
