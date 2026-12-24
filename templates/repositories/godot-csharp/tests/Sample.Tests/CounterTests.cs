using Sample.Core;
using Xunit;

namespace Sample.Tests;

public sealed class CounterTests
{
    [Fact]
    public void StartsAtZero()
    {
        Assert.Equal(0, Counter.InitialCount);
    }

    [Theory]
    [InlineData(0, 1)]
    [InlineData(3, 4)]
    public void AdvancesOneStep(int current, int next)
    {
        Assert.Equal(next, Counter.Advance(current));
    }

    [Fact]
    public void CannotWrap()
    {
        Assert.Throws<OverflowException>(() => Counter.Advance(int.MaxValue));
    }
}
