//go:build e2e

package e2e

import (
	"bytes"
	"context"
	"errors"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"runtime"
	"strings"
	"syscall"
	"testing"
	"time"
)

func TestGreeting(t *testing.T) {
	binary := os.Getenv("STARTER_E2E_BINARY")
	reports := os.Getenv("STARTER_E2E_REPORTS")
	if !filepath.IsAbs(binary) || !filepath.IsAbs(reports) {
		t.Fatal("set STARTER_E2E_BINARY and STARTER_E2E_REPORTS to absolute paths or run task test:e2e")
	}
	name := filepath.Base(binary)
	if runtime.GOOS == "windows" {
		name = strings.TrimSuffix(name, ".exe")
	}

	cases := []struct {
		name   string
		args   []string
		stdout string
		stderr string
		exit   int
	}{
		{name: "ada", args: []string{"greet", "Ada"}, stdout: "Hello, Ada!\n"},
		{name: "unicode", args: []string{"greet", "Zoë Lee"}, stdout: "Hello, Zoë Lee!\n"},
		{name: "blank", args: []string{"greet", "   "}, stderr: "Usage: " + name + " greet NAME\n", exit: 2},
		{name: "missing", args: []string{"greet"}, stderr: "Usage: " + name + " greet NAME\n", exit: 2},
		{name: "unknown", args: []string{"unknown", "Ada"}, stderr: "Usage: " + name + " greet NAME\n", exit: 2},
		{name: "extra", args: []string{"greet", "Ada", "extra"}, stderr: "Usage: " + name + " greet NAME\n", exit: 2},
	}
	signalContext, stop := signal.NotifyContext(t.Context(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	for _, tc := range cases {
		if !t.Run(tc.name, func(t *testing.T) {
			dir, err := os.MkdirTemp(reports, "profile-")
			if err != nil {
				t.Fatal(err)
			}
			t.Cleanup(func() {
				if err := os.RemoveAll(dir); err != nil {
					t.Errorf("remove temporary profile %q: %v", dir, err)
				}
			})
			workspace := filepath.Join(dir, "empty workspace")
			if err := os.Mkdir(workspace, 0o700); err != nil {
				t.Fatal(err)
			}
			ctx, cancel := context.WithTimeout(signalContext, 5*time.Second)
			defer cancel()

			var stdout, stderr bytes.Buffer
			cmd := exec.CommandContext(ctx, binary, tc.args...)
			cmd.WaitDelay = time.Second
			cmd.Dir = workspace
			cmd.Env = []string{"HOME=" + dir, "USERPROFILE=" + dir, "APPDATA=" + dir, "LOCALAPPDATA=" + dir, "TMPDIR=" + dir, "TEMP=" + dir, "TMP=" + dir}
			if runtime.GOOS == "windows" {
				cmd.Env = append(cmd.Env, "SystemRoot="+os.Getenv("SystemRoot"))
			}
			cmd.Stdout, cmd.Stderr = &stdout, &stderr
			err = runProduct(cmd)

			status := "did not start\n"
			if cmd.ProcessState != nil {
				status = cmd.ProcessState.String() + "\n"
			}
			for filename, content := range map[string][]byte{
				"stdout": stdout.Bytes(), "stderr": stderr.Bytes(), "status": []byte(status),
			} {
				if err := os.WriteFile(filepath.Join(reports, tc.name+"."+filename), content, 0o600); err != nil {
					t.Fatal(err)
				}
			}
			if errors.Is(ctx.Err(), context.DeadlineExceeded) {
				t.Fatalf("application exceeded its 5-second deadline (%s): %v", reports, err)
			}
			if ctx.Err() != nil {
				t.Fatalf("application check interrupted: %v (%s)", ctx.Err(), reports)
			}
			var exit int
			if failure, ok := errors.AsType[*exec.ExitError](err); ok {
				exit = failure.ExitCode()
			} else if err != nil {
				t.Fatalf("run %q: %v", binary, err)
			}
			if exit != tc.exit || stdout.String() != tc.stdout || stderr.String() != tc.stderr {
				t.Fatalf("exit %d, stdout %q, stderr %q; want exit %d, stdout %q, stderr %q (%s)",
					exit, stdout.String(), stderr.String(), tc.exit, tc.stdout, tc.stderr, reports)
			}
		}) {
			return
		}
	}
}
