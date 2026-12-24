using Xunit;

namespace Sample.Tests;

public sealed class GreetingTests
{
    [Theory]
    [InlineData("Ada", "Hello, Ada!")]
    [InlineData("Zoë Lee", "Hello, Zoë Lee!")]
    public void CreatesGreeting(string name, string expected)
    {
        Assert.Equal(expected, Greeting.Create(name));
    }
}
