package demo;

public record Report(String language, int value) {
    public static Report sample() {
        return new Report("Java", 42);
    }
}
