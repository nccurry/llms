namespace Sample;

public readonly record struct MissingName;

public union GreetingResult(string, MissingName);

public static class Greeting
{
    public static GreetingResult Create(string? name) =>
        string.IsNullOrWhiteSpace(name) ? new MissingName() : $"Hello, {name}!";
}
