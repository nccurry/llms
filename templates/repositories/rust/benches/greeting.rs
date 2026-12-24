use std::hint::black_box;
use std::time::Duration;

use criterion::{Criterion, criterion_group, criterion_main};

fn greeting(criterion: &mut Criterion) {
    criterion.bench_function("greeting", |bench| {
        bench.iter(|| sample::greeting(black_box("Ada")));
    });
}

criterion_group! {
    name = benches;
    config = Criterion::default()
        .sample_size(10)
        .warm_up_time(Duration::from_secs(1))
        .measurement_time(Duration::from_secs(2));
    targets = greeting
}
criterion_main!(benches);
