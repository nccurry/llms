using System.ComponentModel;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Runtime.Versioning;
using Microsoft.Win32.SafeHandles;

namespace Sample.Tests;

internal static class ProductProcess
{
    internal static void IsolateOnLinux(ProcessStartInfo startInfo)
    {
        // setsid keeps the product and its children in a group even if the product exits first.
        startInfo.ArgumentList.Insert(0, startInfo.FileName);
        startInfo.FileName = "/usr/bin/setsid";
    }

    internal static SafeFileHandle? CreateWindowsJob()
    {
        if (!OperatingSystem.IsWindows())
        {
            return null;
        }

        var job = CreateJobObject(0, 0);
        var limits = new ExtendedJobLimits { LimitFlags = 0x2000 }; // JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if (job.IsInvalid || !SetInformationJobObject(job, 9, ref limits, Marshal.SizeOf<ExtendedJobLimits>()))
        {
            var error = Marshal.GetLastPInvokeError();
            job.Dispose();
            throw new Win32Exception(error, "Unable to create a job for the published application.");
        }

        return job;
    }

    [SupportedOSPlatform("windows")]
    internal static void AttachToWindowsJob(Process process, SafeFileHandle job)
    {
        if (!AssignProcessToJobObject(job, process.SafeHandle))
        {
            var error = Marshal.GetLastPInvokeError();
            if (!process.HasExited)
            {
                process.Kill(entireProcessTree: true);
            }

            throw new Win32Exception(error, "Unable to attach the published application to its job.");
        }
    }

    internal static void Stop(Process process, SafeFileHandle? job)
    {
        if (job is not null)
        {
            job.Dispose();
            return;
        }

        if (OperatingSystem.IsLinux() && Kill(-process.Id, 9) == 0)
        {
            return;
        }

        // If cancellation arrived before setsid created the group, stop the initial process.
        if (!process.HasExited)
        {
            process.Kill(entireProcessTree: true);
        }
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
