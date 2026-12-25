package pricing

import (
	"errors"
	"testing"
)

func TestOrderTotal(t *testing.T) {
	tests := []struct {
		name  string
		lines []Line
		want  int64
	}{
		{"[P0] adds up lines", []Line{{1_999, 2}, {500, 1}}, 4_498},
		{"[P0] just below discount", []Line{{9_999, 1}}, 9_999},
		{"[P0] exactly at discount", []Line{{10_000, 1}}, 9_000},
		// 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
		{"[P0] half cent rounds up", []Line{{10_005, 1}}, 9_004},
		{"below half rounds down", []Line{{10_004, 1}}, 9_004},
		{"free item", []Line{{0, 1}}, 0},
		{"largest quantity", []Line{{1, 999}}, 999},
		{"largest price", []Line{{10_000_000, 1}}, 9_000_000},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := OrderTotal(tt.lines)
			if err != nil {
				t.Fatalf("unexpected error: %v", err)
			}
			if got != tt.want {
				t.Errorf("got %d cents, want %d", got, tt.want)
			}
		})
	}
}

func TestOrderTotalRejects(t *testing.T) {
	tests := []struct {
		name  string
		lines []Line
		want  error
	}{
		{"[P1] empty order", nil, ErrNoLines},
		{"[P1] quantity zero", []Line{{100, 0}}, ErrQuantity},
		{"quantity negative", []Line{{100, -1}}, ErrQuantity},
		{"quantity too large", []Line{{100, 1_000}}, ErrQuantity},
		{"[P1] price negative", []Line{{-1, 1}}, ErrUnitPrice},
		{"price too large", []Line{{10_000_001, 1}}, ErrUnitPrice},
		{"second line is bad", []Line{{100, 1}, {100, 0}}, ErrQuantity},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if _, err := OrderTotal(tt.lines); !errors.Is(err, tt.want) {
				t.Errorf("got error %v, want %v", err, tt.want)
			}
		})
	}
}

// FuzzOrderTotal checks rules that hold for every order.
// `go test` runs the seed values; `go test -fuzz=FuzzOrderTotal ./pricing` invents more.
func FuzzOrderTotal(f *testing.F) {
	f.Add(int64(10_005), int64(1))
	f.Add(int64(-1), int64(0))
	f.Fuzz(func(t *testing.T, price, quantity int64) {
		got, err := OrderTotal([]Line{{price, quantity}})
		if err != nil {
			return
		}
		if subtotal := price * quantity; got < 0 || got > subtotal {
			t.Errorf("total %d is outside 0..%d", got, subtotal)
		}
	})
}
