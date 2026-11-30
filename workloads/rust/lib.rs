#[derive(Debug, PartialEq, Eq)]
pub struct Report {
    pub language: &'static str,
    pub value: i32,
}

pub fn sample() -> Report {
    Report {
        language: "Rust",
        value: 42,
    }
}
