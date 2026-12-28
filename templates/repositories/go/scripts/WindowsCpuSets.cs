using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Runtime.InteropServices;

// Windows CPU indices are local to a processor group.
public static class WindowsCpuSets
{
    [DllImport("kernel32.dll")]
    public static extern ushort GetActiveProcessorGroupCount();

    [StructLayout(LayoutKind.Explicit)]
    public struct CpuSet
    {
        [FieldOffset(12)] public ushort Group;
        [FieldOffset(14)] public byte Index;
        [FieldOffset(18)] public byte EfficiencyClass;
        [FieldOffset(19)] public byte Flags;
    }

    public static CpuSet[] Read()
    {
        GetSystemCpuSetInformation(IntPtr.Zero, 0, out var length, IntPtr.Zero, 0);
        if (length == 0)
        {
            throw new Win32Exception(Marshal.GetLastWin32Error());
        }

        var buffer = Marshal.AllocHGlobal(checked((int)length));
        try
        {
            if (!GetSystemCpuSetInformation(buffer, length, out var returned, IntPtr.Zero, 0))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }

            var sets = new List<CpuSet>();
            var offset = 0;
            while (offset < returned)
            {
                if (returned - offset < 8)
                {
                    throw new InvalidOperationException("Incomplete Windows CPU set header.");
                }

                var entry = IntPtr.Add(buffer, offset);
                var size = Marshal.ReadInt32(entry);
                if (size < 8 || size > returned - offset)
                {
                    throw new InvalidOperationException("Invalid Windows CPU set record size.");
                }

                // SYSTEM_CPU_SET_INFORMATION is variable-sized; type 0 is CpuSetInformation.
                if (Marshal.ReadInt32(entry, 4) == 0)
                {
                    if (size < Marshal.SizeOf<CpuSet>())
                    {
                        throw new InvalidOperationException("Incomplete Windows CPU set record.");
                    }

                    sets.Add(Marshal.PtrToStructure<CpuSet>(entry));
                }

                offset += size;
            }

            return sets.ToArray();
        }
        finally
        {
            Marshal.FreeHGlobal(buffer);
        }
    }

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool GetSystemCpuSetInformation(IntPtr information, uint length, out uint returnedLength,
        IntPtr process, uint flags);
}
