package greeting

import "testing"

func TestFor(t *testing.T) {
	t.Parallel()

	tests := []struct {
		name string
		want string
	}{
		{"Ada", "Hello, Ada!"},
		{"Zoë Lee", "Hello, Zoë Lee!"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			t.Parallel()

			if got := For(tt.name); got != tt.want {
				t.Fatalf("For(%q) = %q, want %q", tt.name, got, tt.want)
			}
		})
	}
}

func BenchmarkGreeting(b *testing.B) {
	for b.Loop() {
		For("Ada")
	}
}
