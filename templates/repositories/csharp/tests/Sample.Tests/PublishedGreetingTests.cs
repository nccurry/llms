using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using Xunit;

namespace Sample.Tests;

[Trait("Suite", "E2E")]
public sealed class PublishedGreetingTests
{
    [Theory]
    [InlineData("ada", new[] { "greet", "Ada" }, "Hello, Ada!", 0)]
    [InlineData("unicode", new[] { "greet", "Zoë Lee" }, "Hello, Zoë Lee!", 0)]
    [InlineData("blank", new[] { "greet", "   " }, "", 2)]
    [InlineData("missing", new[] { "greet" }, "", 2)]
    [InlineData("unknown", new[] { "unknown", "Ada" }, "", 2)]
    [InlineData("extra", new[] { "greet", "Ada", "extra" }, "", 2)]
    public async Task RunsPublishedProgram(string testCase, string[] arguments, string greeting, int expectedExit)
    {
        var binary = RequiredPath("STARTER_E2E_BINARY");
        var dotnet = RequiredPath("STARTER_E2E_DOTNET");
        var reports = RequiredPath("STARTER_E2E_REPORTS");
        var profile = Directory.CreateDirectory(Path.Combine(reports, "profile-" + testCase));
        var workingDirectory = profile.CreateSubdirectory("empty workspace");
        var stdoutPath = Path.Combine(reports, testCase + ".stdout");
        var stderrPath = Path.Combine(reports, testCase + ".stderr");
        var statusPath = Path.Combine(reports, testCase + ".status");
        var testCancellation = TestContext.Current.CancellationToken;

        try
        {
            var startInfo = new ProcessStartInfo(dotnet)
            {
                WorkingDirectory = workingDirectory.FullName,
                RedirectStandardInput = true,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false
            };
            startInfo.ArgumentList.Add(binary);
            foreach (var argument in arguments)
            {
                startInfo.ArgumentList.Add(argument);
            }

            startInfo.Environment.Clear();
            foreach (var variable in new[] { "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME", "TMPDIR", "TEMP", "TMP" })
            {
                startInfo.Environment[variable] = profile.FullName;
            }
            if (OperatingSystem.IsWindows())
            {
                startInfo.Environment["SystemRoot"] = Environment.GetEnvironmentVariable("SystemRoot");
            }

            if (OperatingSystem.IsLinux())
            {
                ProductProcess.IsolateOnLinux(startInfo);
            }

            int exitCode = await RunProduct(startInfo, stdoutPath, stderrPath, statusPath, testCancellation);
            var stdout = await File.ReadAllBytesAsync(stdoutPath, testCancellation);
            var stderr = await File.ReadAllBytesAsync(stderrPath, testCancellation);
            var expectedStdout = expectedExit == 0 ? greeting + Environment.NewLine : "";
            var expectedStderr = expectedExit == 0 ? "" : $"Usage: {Path.GetFileNameWithoutExtension(binary)} greet NAME{Environment.NewLine}";

            Assert.Equal(expectedExit, exitCode);
            Assert.Equal(Encoding.UTF8.GetBytes(expectedStdout), stdout);
            Assert.Equal(Encoding.UTF8.GetBytes(expectedStderr), stderr);
        }
        finally
        {
            profile.Delete(recursive: true);
        }
    }

    private static async Task<int> RunProduct(
        ProcessStartInfo startInfo, string stdoutPath, string stderrPath, string statusPath, CancellationToken testCancellation)
    {
        await using var stdout = File.Create(stdoutPath);
        await using var stderr = File.Create(stderrPath);
        using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(5));
        using var stop = CancellationTokenSource.CreateLinkedTokenSource(testCancellation, timeout.Token);
        using var capture = new CancellationTokenSource();
        using var interrupt = PosixSignalRegistration.Create(PosixSignal.SIGINT, context =>
        {
            context.Cancel = true;
            stop.Cancel();
        });
        using var terminate = OperatingSystem.IsLinux()
            ? PosixSignalRegistration.Create(PosixSignal.SIGTERM, context =>
            {
                context.Cancel = true;
                stop.Cancel();
            })
            : null;
        using var job = ProductProcess.CreateWindowsJob();

        stop.Token.ThrowIfCancellationRequested();
        using var process = Process.Start(startInfo) ?? throw new InvalidOperationException("Unable to start the published application.");
        if (OperatingSystem.IsWindows() && job is not null)
        {
            ProductProcess.AttachToWindowsJob(process, job);
        }

        process.StandardInput.Close();
        var completion = Task.WhenAll(
            process.WaitForExitAsync(capture.Token),
            process.StandardOutput.BaseStream.CopyToAsync(stdout, capture.Token),
            process.StandardError.BaseStream.CopyToAsync(stderr, capture.Token));
        try
        {
            await completion.WaitAsync(stop.Token);
        }
        catch (OperationCanceledException) when (stop.IsCancellationRequested)
        {
            ProductProcess.Stop(process, job);

            var reason = timeout.IsCancellationRequested ? "Application exceeded its 5-second deadline." : "Application check was cancelled.";
            await File.WriteAllTextAsync(statusPath, reason, CancellationToken.None);
            capture.CancelAfter(TimeSpan.FromSeconds(1));
            try
            {
                await completion.WaitAsync(capture.Token);
            }
            catch (OperationCanceledException) when (capture.IsCancellationRequested)
            {
                throw new TimeoutException($"{reason} Process output did not close during cleanup. See {statusPath}.");
            }

            throw new TimeoutException($"{reason} See {statusPath}.");
        }

        catch
        {
            ProductProcess.Stop(process, job);
            throw;
        }

        ProductProcess.Stop(process, job);
        await File.WriteAllTextAsync(statusPath, $"Exit code: {process.ExitCode}{Environment.NewLine}", testCancellation);
        return process.ExitCode;
    }

    private static string RequiredPath(string variable)
    {
        var value = Environment.GetEnvironmentVariable(variable);
        if (value is null || !Path.IsPathFullyQualified(value))
        {
            throw new InvalidOperationException($"Set {variable} to an absolute path or run task test:e2e.");
        }

        return value;
    }
}
