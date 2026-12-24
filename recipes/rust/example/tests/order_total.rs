use libtest_mimic::{Arguments, Trial};
use orders::{Line, OrderError, order_total};

/// One named test: the lines as (unit price, quantity) and the expected result.
fn case(name: &str, lines: &[(i64, i64)], expected: Result<i64, OrderError>) -> Trial {
    let lines: Vec<Line> = lines
        .iter()
        .map(|&(unit_price_cents, quantity)| Line {
            unit_price_cents,
            quantity,
        })
        .collect();
    Trial::test(name, move || {
        let actual = order_total(&lines);
        if actual == expected {
            Ok(())
        } else {
            Err(format!("expected {expected:?}, got {actual:?}").into())
        }
    })
}

fn main() {
    use OrderError::{NoLines, Quantity, UnitPrice};

    let tests = vec![
        case("[P0] adds up lines", &[(1_999, 2), (500, 1)], Ok(4_498)),
        case("[P0] just below discount", &[(9_999, 1)], Ok(9_999)),
        case("[P0] exactly at discount", &[(10_000, 1)], Ok(9_000)),
        // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
        case("[P0] half cent rounds up", &[(10_005, 1)], Ok(9_004)),
        case("below half rounds down", &[(10_004, 1)], Ok(9_004)),
        case("free item", &[(0, 1)], Ok(0)),
        case("largest quantity", &[(1, 999)], Ok(999)),
        case("largest price", &[(10_000_000, 1)], Ok(9_000_000)),
        case("[P1] empty order", &[], Err(NoLines)),
        case("[P1] quantity zero", &[(100, 0)], Err(Quantity)),
        case("quantity negative", &[(100, -1)], Err(Quantity)),
        case("quantity too large", &[(100, 1_000)], Err(Quantity)),
        case("[P1] price negative", &[(-1, 1)], Err(UnitPrice)),
        case("price too large", &[(10_000_001, 1)], Err(UnitPrice)),
        case("second line is bad", &[(100, 1), (100, 0)], Err(Quantity)),
    ];
    libtest_mimic::run(&Arguments::from_args(), tests).exit();
}
