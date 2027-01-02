#nullable enable

using System;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.Win32.SafeHandles;

/// <summary>What a program did: how it ended and the exact bytes that it wrote.</summary>
public sealed record ProductResult(string Status, bool Interrupted, byte[] Stdout, byte[] Stderr);

/// <summary>Runs a program with a deadline and stops every process that it started.</summary>
public static class ProductRunner
{
    private static readonly TimeSpan Deadline = TimeSpan.FromSeconds(5);
    private static readonly TimeSpan Cleanup = TimeSpan.FromSeconds(1);

    public static ProductResult Run(ProcessStartInfo startInfo)
    {
        startInfo.RedirectStandardInput = startInfo.RedirectStandardOutput = startInfo.RedirectStandardError = true;
        if (OperatingSystem.IsLinux())
        {
            // setsid keeps the product and its children in a group even if the product exits first.
            startInfo.ArgumentList.Insert(0, startInfo.FileName);
            startInfo.FileName = "/usr/bin/setsid";
        }

        using var stop = new CancellationTokenSource();
        void Interrupt(PosixSignalContext context)
        {
            context.Cancel = true;
            stop.Cancel();
        }
        using var interrupt = PosixSignalRegistration.Create(PosixSignal.SIGINT, Interrupt);
        using var terminate = PosixSignalRegistration.Create(PosixSignal.SIGTERM, Interrupt);
        using var job = OperatingSystem.IsWindows() ? CreateJob() : null;
        using var process = Process.Start(startInfo) ?? throw new InvalidOperationException("Unable to start the product.");
        using var stdout = new MemoryStream();
        using var stderr = new MemoryStream();
        Task completion;
        string? failure = null;
        try
        {
            if (job is not null && !AssignProcessToJobObject(job, process.SafeHandle))
            {
                var error = Marshal.GetLastPInvokeError();
                // A short program can end before it joins the job.
                if (!process.WaitForExit(Cleanup))
                {
                    throw new Win32Exception(error, "Unable to attach the product to its job.");
                }
            }

            process.StandardInput.Close();
            completion = Task.WhenAll(
                process.WaitForExitAsync(),
                process.StandardOutput.BaseStream.CopyToAsync(stdout),
                process.StandardError.BaseStream.CopyToAsync(stderr));
            if (!completion.Wait((int)Deadline.TotalMilliseconds, stop.Token))
            {
                failure = process.HasExited
                    ? "exited and left an output stream open"
                    : $"exceeded its {Deadline.TotalSeconds}-second deadline";
            }
        }
        catch (OperationCanceledException)
        {
            completion = Task.CompletedTask;
            failure = "was interrupted";
        }
        finally
        {
            Stop(process, job);
        }

        if (stop.IsCancellationRequested || !completion.Wait(Cleanup))
        {
            return new ProductResult(failure ?? "was interrupted", stop.IsCancellationRequested, [], []);
        }

        return new ProductResult(failure ?? $"exit {process.ExitCode}", false, stdout.ToArray(), stderr.ToArray());
    }

    private static void Stop(Process process, SafeFileHandle? job)
    {
        job?.Dispose();
        if (OperatingSystem.IsLinux() && Kill(-process.Id, 9) == 0)
        {
            return;
        }

        // Covers a process that never reached its job or group.
        if (!process.HasExited)
        {
            process.Kill(entireProcessTree: true);
        }
    }

    private static SafeFileHandle CreateJob()
    {
        var job = CreateJobObject(0, 0);
        var limits = new ExtendedJobLimits { LimitFlags = 0x2000 }; // JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if (job.IsInvalid || !SetInformationJobObject(job, 9, ref limits, Marshal.SizeOf<ExtendedJobLimits>()))
        {
            var error = Marshal.GetLastPInvokeError();
            job.Dispose();
            throw new Win32Exception(error, "Unable to create a job for the product.");
        }

        return job;
    }

    // JOBOBJECT_EXTENDED_LIMIT_INFORMATION on Windows x64. All fields except LimitFlags are zero.
    [StructLayout(LayoutKind.Explicit, Size = 144)]
    private struct ExtendedJobLimits
    {
        [FieldOffset(16)]
        public uint LimitFlags;
    }

    [DllImport("kernel32.dll", EntryPoint = "CreateJobObjectW", SetLastError = true)]
    private static extern SafeFileHandle CreateJobObject(nint attributes, nint name);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool SetInformationJobObject(SafeFileHandle job, int informationClass, ref ExtendedJobLimits limits, int size);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool AssignProcessToJobObject(SafeFileHandle job, SafeProcessHandle process);

    [DllImport("libc", EntryPoint = "kill", SetLastError = true)]
    private static extern int Kill(int processId, int signal);
}
