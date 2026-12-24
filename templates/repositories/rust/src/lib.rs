/// Builds a greeting for a person's name.
///
/// ```
/// assert_eq!(sample::greeting("Ada"), "Hello, Ada!");
/// ```
pub fn greeting(name: &str) -> String {
    format!("Hello, {name}!")
}

#[cfg(test)]
mod tests {
    use super::greeting;

    #[test]
    fn greets_ada() {
        assert_eq!(greeting("Ada"), "Hello, Ada!");
    }

    #[test]
    fn greets_a_name_with_spaces_and_unicode() {
        assert_eq!(greeting("Zoë Lee"), "Hello, Zoë Lee!");
    }
}
