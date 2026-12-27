using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;

// Restart Manager is only queried for file usage. No process is stopped or restarted.
internal static class FileOwners {
    [StructLayout(LayoutKind.Sequential)]
    internal struct Identity {
        internal int Pid;
        internal uint Low, High;
        internal bool Matches(int pid,long start) {
            return pid>0 && start>0 && Pid==pid && Low==(uint)start && High==(uint)(start>>32);
        }
    }
    [StructLayout(LayoutKind.Sequential,CharSet=CharSet.Unicode)]
    struct Owner {
        public Identity Process;
        [MarshalAs(UnmanagedType.ByValTStr,SizeConst=256)] public string Name;
        [MarshalAs(UnmanagedType.ByValTStr,SizeConst=64)] public string Service;
        public uint Type, Status, Session;
        public int Restartable;
    }
    const string Lib="rstrtmgr.dll";
    [DllImport(Lib,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern int RmStartSession(out uint handle,uint flags,StringBuilder key);
    [DllImport(Lib,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern int RmRegisterResources(uint handle,uint count,string[] files,uint n,IntPtr apps,uint m,IntPtr services);
    [DllImport(Lib)]
    static extern int RmGetList(uint handle,out uint needed,ref uint count,[Out] Owner[] owners,ref uint reasons);
    [DllImport(Lib)]
    static extern int RmEndSession(uint handle);

    internal static bool HeldBy(string file,int pid,long start) {
        uint handle;
        int rc=RmStartSession(out handle,0,new StringBuilder(33));
        if(rc!=0) throw new System.ComponentModel.Win32Exception(rc);
        try {
            rc=RmRegisterResources(handle,1,new[]{file},0,IntPtr.Zero,0,IntPtr.Zero);
            if(rc!=0) throw new System.ComponentModel.Win32Exception(rc);
            var owners=new Owner[4];
            for(int attempt=0;attempt<3;attempt++) {
                uint count=(uint)owners.Length,needed,reasons=0;
                rc=RmGetList(handle,out needed,ref count,owners,ref reasons);
                if(rc==0) return owners.Take((int)count).Any(o=>o.Process.Matches(pid,start));
                if(rc!=234 || needed>4096) break;
                owners=new Owner[needed];
            }
            throw new System.ComponentModel.Win32Exception(rc);
        } finally { RmEndSession(handle); }
    }
}

internal sealed class StoreProbe {
    internal int Candidates, LiveFiles, Matched;
    internal int? Error;
    internal string Method="none", Reason="unknown";
    internal string Select(IList<string> files,Func<string,bool> live,Func<string,bool> owns) {
        Candidates=files.Count;
        if(Candidates==0) { Reason="missing"; throw new IOException("没有找到 Skydive 任务库，请先完成设置。"); }
        var active=files.Where(live).ToArray();
        LiveFiles=active.Length;
        if(LiveFiles==0) { Reason="inactive"; throw new IOException("没有处于活动状态的任务库，请打开 Skydive。"); }
        if(Candidates==1) { Method="single"; Reason="selected"; return active[0]; }
        Method="restart_manager";
        if(owns==null) { Reason="client_required"; throw new IOException("检测到多个任务库，请在 Skydive 所在的桌面会话运行。"); }
        string selected=null;
        try {
            foreach(string file in active) if(owns(file)) { Matched++; selected=file; }
        } catch(System.ComponentModel.Win32Exception ex) {
            Reason="probe_failed"; Error=ex.NativeErrorCode;
            throw new IOException("无法核对 Skydive 任务库占用情况，Windows 错误 "+Error+"。");
        }
        if(Matched!=1) {
            Reason=Matched==0 ? "no_match" : "ambiguous";
            throw new IOException("检测到 "+Candidates+" 个任务库，当前 Skydive 实例匹配 "+Matched+" 个，无法唯一确定。");
        }
        Reason="selected";
        return selected;
    }
    internal object Report() {
        return new {candidates=Candidates,wal_shm=LiveFiles,matched=Matched,method=Method,reason=Reason,win32_error=Error};
    }
}
