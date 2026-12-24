using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text.Json;
using Xunit;

namespace Sample.Tests;

[Trait("Suite", "E2E")]
public sealed class HeadlessGameTests
{
    [Theory]
    [InlineData("advance", 0)]
    [InlineData("invalid", 2)]
    [InlineData("missing-scene", 1)]
    public async Task ExercisesMainScene(string testCase, int expectedExit)
    {
        var editor = RequiredPath("STARTER_E2E_EDITOR");
        var project = RequiredPath("STARTER_E2E_PROJECT");
        await CheckGame(editor, project, "project-" + testCase, testCase, expectedExit);
        if (OperatingSystem.IsLinux())
        {
            await CheckGame(RequiredPath("STARTER_E2E_BINARY"), null, "export-" + testCase, testCase, expectedExit);
        }
    }

    private static async Task CheckGame(string binary, string? project, string label, string testCase, int expectedExit)
    {
        var reports = RequiredPath("STARTER_E2E_REPORTS");
        var profile = Directory.CreateDirectory(Path.Combine(reports, label + "-profile"));
        var stdoutPath = Path.Combine(reports, label + ".stdout");
        var stderrPath = Path.Combine(reports, label + ".stderr");
        var statusPath = Path.Combine(reports, label + ".status");
        var cancellation = TestContext.Current.CancellationToken;

        try
        {
            var workingDirectory = profile.CreateSubdirectory("empty workspace");
            var startInfo = new ProcessStartInfo(binary)
            {
                WorkingDirectory = workingDirectory.FullName,
                RedirectStandardInput = true,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false
            };
            startInfo.ArgumentList.Add("--headless");
            if (project is not null)
            {
                startInfo.ArgumentList.Add("--path");
                startInfo.ArgumentList.Add(project);
            }
            startInfo.ArgumentList.Add("--");
            startInfo.ArgumentList.Add("--smoke");
            startInfo.ArgumentList.Add(testCase == "invalid" ? "invalid" : "advance");
            if (testCase == "missing-scene")
            {
                startInfo.ArgumentList.Add("res://Missing.tscn");
            }

            startInfo.Environment.Clear();
            foreach (var variable in new[] { "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
                "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "TMPDIR", "TEMP", "TMP" })
            {
                startInfo.Environment[variable] = profile.FullName;
            }
            if (project is not null)
            {
                startInfo.Environment["DOTNET_ROOT"] = Path.GetDirectoryName(RequiredPath("STARTER_E2E_DOTNET"));
            }
            if (OperatingSystem.IsWindows())
            {
                startInfo.Environment["SystemRoot"] = Environment.GetEnvironmentVariable("SystemRoot");
            }
            if (OperatingSystem.IsLinux())
            {
                ProductProcess.IsolateOnLinux(startInfo);
            }

            var exitCode = await RunProduct(startInfo, stdoutPath, stderrPath, statusPath, cancellation);
            var stderr = await File.ReadAllTextAsync(stderrPath, cancellation);
            var results = profile.GetFiles("smoke.json", SearchOption.AllDirectories);
            if (expectedExit == 0)
            {
                Assert.True(exitCode == 0, $"Expected exit 0, got {exitCode}. {stderr} Logs: {reports}");
                Assert.DoesNotContain("ERROR:", stderr, StringComparison.Ordinal);
                var freshResult = Assert.Single(results);
                var resultPath = Path.Combine(reports, label + ".json");
                freshResult.MoveTo(resultPath);
                using var json = JsonDocument.Parse(await File.ReadAllTextAsync(resultPath, cancellation));
                const int initialCount = 0;
                const int expectedCount = 1;
                Assert.Equal(initialCount, json.RootElement.GetProperty("before").GetInt32());
                Assert.Equal(initialCount.ToString(CultureInfo.InvariantCulture), json.RootElement.GetProperty("initialDisplay").GetString());
                Assert.Equal(expectedCount, json.RootElement.GetProperty("after").GetInt32());
                Assert.Equal(expectedCount.ToString(CultureInfo.InvariantCulture), json.RootElement.GetProperty("display").GetString());
            }
            else
            {
                Assert.True(exitCode == expectedExit, $"Expected exit {expectedExit}, got {exitCode}. {stderr} Logs: {reports}");
                Assert.Contains(testCase == "invalid" ? "Usage: -- --smoke advance" : "res://Missing.tscn", stderr, StringComparison.Ordinal);
                Assert.Empty(results);
            }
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
        using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(10));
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
        using var process = Process.Start(startInfo) ?? throw new InvalidOperationException("Unable to start Godot.");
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

            var reason = timeout.IsCancellationRequested ? "Game exceeded its 10-second deadline." : "Game check was cancelled.";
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
