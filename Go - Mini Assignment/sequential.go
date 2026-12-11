package main
 
import (
	"fmt"
	"io"
	"net/http"
	"net/url"
	"regexp"
	"time"
)
 
const (
	startURL = "https://quotes.toscrape.com/"
	maxDepth = 3
)
 
var hrefRe = regexp.MustCompile(`(?i)href\s*=\s*"([^"]+)"`)
 
func main() {
	start := time.Now()
	visited := make(map[string]struct{})
	bestDepth := make(map[string]int)
	crawl(startURL, 0, visited, bestDepth)
	fmt.Printf("pages: %d\n", len(visited))
	fmt.Printf("elapsed: %v\n", time.Since(start))
}
 
func crawl(raw string, depth int, visited map[string]struct{}, bestDepth map[string]int) {
	if depth > maxDepth {
		return
	}
	u, err := url.Parse(raw)
	if err != nil {
		return
	}
	u.Fragment = ""
	key := u.String()
	if previousDepth, ok := bestDepth[key]; ok && previousDepth <= depth {
		return
	}
	visited[key] = struct{}{}
	bestDepth[key] = depth
 
	fmt.Printf("depth %d  %s\n", depth, key)
 
	body, err := fetch(key)
	if err != nil {
		fmt.Printf("  error: %v\n", err)
		return
	}
 
	if depth == maxDepth {
		return
	}
	for _, link := range linksOn(key, body) {
		crawl(link, depth+1, visited, bestDepth)
	}
}
 
func fetch(raw string) (string, error) {
	resp, err := http.Get(raw)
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