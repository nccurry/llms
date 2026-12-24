using Xunit;

namespace Sample.Tests;

public sealed class GreetingTests
{
    [Theory]
    [InlineData("Ada", "Hello, Ada!")]
    [InlineData("Zoë Lee", "Hello, Zoë Lee!")]
    public void CreatesGreeting(string name, string expected)
    {
        Assert.Equal(expected, Assert.IsType<string>(Greeting.Create(name).Value));
    }

    [Theory]
    [InlineData(null)]
    [InlineData("")]
    [InlineData("   ")]
    public void RejectsMissingName(string? name)
    {
        Assert.IsType<MissingName>(Greeting.Create(name).Value);
    }
}
