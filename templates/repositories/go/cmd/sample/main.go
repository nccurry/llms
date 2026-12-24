package main

import (
	"fmt"
	"io"
	"os"
	"strings"

	"example.com/sample/internal/greeting"
)

func main() {
	os.Exit(run(os.Args[1:], os.Stdout, os.Stderr))
}

func run(args []string, stdout, stderr io.Writer) int {
	if len(args) != 2 || args[0] != "greet" || strings.TrimSpace(args[1]) == "" {
		_, _ = fmt.Fprintln(stderr, "Usage: sample greet NAME")
		return 2
	}

	if _, err := fmt.Fprintln(stdout, greeting.For(args[1])); err != nil {
		_, _ = fmt.Fprintln(stderr, err)
		return 1
	}

	return 0
}
