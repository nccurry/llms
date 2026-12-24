using System.Reflection;
using System.Text;
using Sample;

Console.OutputEncoding = Encoding.UTF8;
if (args is not ["greet", var name] || string.IsNullOrWhiteSpace(name))
{
    Console.Error.WriteLine($"Usage: {Assembly.GetExecutingAssembly().GetName().Name} greet NAME");
    return 2;
}

Console.WriteLine(Greeting.Create(name));
return 0;
