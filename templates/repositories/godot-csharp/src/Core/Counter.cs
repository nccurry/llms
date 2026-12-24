namespace Sample.Core;

public static class Counter
{
    public const int InitialCount = 0;

    public static int Advance(int count) => checked(count + 1);
}
