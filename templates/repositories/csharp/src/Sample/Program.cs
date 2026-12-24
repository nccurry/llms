using System.Reflection;
using System.Text;
using Sample;

Console.OutputEncoding = Encoding.UTF8;
var result = Greeting.Create(args is ["greet", var name] ? name : null);
var (output, message, exitCode) = result switch
{
    string greeting => (Console.Out, greeting, 0),
    MissingName => (Console.Error, $"Usage: {Assembly.GetExecutingAssembly().GetName().Name} greet NAME", 2)
};
output.WriteLine(message);
return exitCode;
