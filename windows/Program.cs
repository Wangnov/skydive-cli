using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;

[assembly:System.Reflection.AssemblyFileVersion(Program.Version+".0")]
[assembly:System.Reflection.AssemblyInformationalVersion(Program.Version)]
[assembly:System.Reflection.AssemblyProduct("Skydive CLI")]

internal static class Program {
    internal const string Version="0.3.1";
    static string currentId;
    static int Print(object data,int code=0) {
        Console.WriteLine(new JavaScriptSerializer().Serialize(data)); return code;
    }
    static int Fail(string message) { return Print(new {error=message},1); }
    internal static string Validate(string[] args) {
        string c=args.Length==0?"help":args[0];
        if(args.Length<=1 && new[]{"help","--help","-h","--version","status"}.Contains(c)) return null;
        if(c=="frame") return "当前版本不使用屏幕截图，请使用 run、send 或 prepare。";
        if(c=="wait" || c=="result") return args.Length==2 && Ticket.ValidId(args[1]) ? null : "无效任务编号";
        if(!(new[]{"run","send","prepare"}.Contains(c)) || !(args.Length==2 || (args.Length==3 && args[1]=="--url")))
            return "参数错误，请查看 --help";
        string s=args.Last();
        if(String.IsNullOrWhiteSpace(s) || s.StartsWith("--",StringComparison.Ordinal) || s.Trim()!=s ||
           s.Length>800 || s.Any(Char.IsControl) || s.Contains('\u2028') || s.Contains('\u2029'))
            return "请输入单行任务，最长 800 个 UTF-16 单元，不含首尾空格。";
        return null;
    }
    internal static string UiHint(Snapshot s,bool? access,bool desktop) {
        if(s.State=="multiple_clients") return "检测到多个 Skydive 实例，请只保留一个。";
        if(s.State=="closed") return "请在同一桌面会话打开 Skydive。";
        if(s.Setup) return "请在 Set Up Skydive 窗口完成设置。";
        if(!desktop) return "请在本机已解锁的交互桌面运行。";
        if(s.Paused) return "Skydive 已暂停，请在官方客户端检查原任务，不要重复派发。";
        if(s.Working || s.Stopped) return "请等待当前任务结束。";
        if(s.HasDraft) return "检测到已有草稿，CLI 不会覆盖。";
        if(s.Blocked) return "Windows 明确拒绝了控件访问，请检查当前终端权限。";
        if(s.Incomplete || s.Ambiguous) return "控件树不完整或有多个候选，无法确认唯一输入框。";
        if(access!=true) return "无法确认官方 Skydive 的 UIAccess。";
        if(s.ReadOnly) return "任务输入框不可写。";
        if(!s.Ready) return s.InputSite ?
            "焦点在输入容器，未识别到 TaskText。请在同一用户有权访问控件的终端复查 status。" :
            "未找到任务控件，请展开 Control computer，在同一桌面检查 status。";
        return null;
    }
    static int Status() {
        bool store=false; string dbError=null;
        var clients=Native.ClientPids();
        int pid=clients.Length==1 ? clients[0] : 0;
        var probe=new StoreProbe();
        if(clients.Length>1) probe.Reason="multiple_clients";
        else {
            try {
                using(var db=new TaskStore(TaskStore.Locate(pid,probe))) {
                    db.HighWater(); store=true; probe.Reason="ok";
                }
            } catch(Exception ex) {
                dbError=ex.Message;
                if(probe.Reason=="selected") probe.Reason="invalid_store";
            }
        }
        bool desktop=Native.HasDesktop();
        bool? access=pid==0 ? null : Native.UIAccess(pid);
        var s=new Snapshot();
        if(pid==0) s.State=clients.Length>1 ? "multiple_clients" : "closed";
        else {
            try { s=new Client(pid).Read(); }
            catch(System.Runtime.InteropServices.COMException ex) { s.Fault(ex); s.Classify(); }
            catch(UnauthorizedAccessException ex) { s.Fault(ex); s.Classify(); }
        }
        bool ready=store && s.Ready && access==true && desktop;
        string uiHint=UiHint(s,access,desktop);
        string hint=String.Join(" ",new[]{dbError,uiHint,
            store && !ready && !s.HasDraft && !s.Working && !s.Stopped && !s.Setup && !s.Paused && pid!=0 ?
            "可以用 prepare 生成请求，手动提交一次后用 wait 取回结果。" : null}.Where(x=>x!=null));
        return Print(new {state=s.State,composer=s.HasEditor,ui_access=access,ready=ready,
            result_store=store,store=probe.Report(),uia=s.Report(desktop),
            source="skydive_task_title",draft=s.HasDraft,hint=hint.Length==0?null:hint});
    }
    static int Poll(TaskStore db,Ticket ticket,string command,Client sender=null) {
        long nextPauseCheck=900;
        var timer=Stopwatch.StartNew();
        var grace=new Stopwatch();
        do {
            var row=ticket.Match(db.Read(ticket));
            if(row!=null && ticket.Row==0) {
                ticket.Row=row.id; ticket.Submission=row.submission_id; ticket.Save(false);
            }
            string answer;
            string state=ticket.Decode(row,out answer);
            if(state=="result" || state=="failed") {
                return Print(new {id=ticket.Id,state=state,task_id=ticket.Row,submission_id=ticket.Submission,
                    text=answer,source="skydive_task_title",request_matched=true},state=="result"?0:2);
            }
            if(command=="send" && row!=null && state=="pending") return Print(new {id=ticket.Id,state="submitted",task_id=row.id});
            // Before the first row exists, the client may require the user's attention.
            // Never click Continue or resubmit. Read-only commands need no UI access.
            if(sender!=null && row==null && timer.ElapsedMilliseconds>=nextPauseCheck) {
                nextPauseCheck=timer.ElapsedMilliseconds+1500;
                if(sender.Read().Paused) return Print(new {id=ticket.Id,state="paused",
                    warning="请在 Skydive 检查暂停提示，处理后用 wait 查询原编号，不要重复提交。"},2);
            }
            if(state=="unverified" && !grace.IsRunning) grace.Start();
            if(command=="result" || grace.ElapsedMilliseconds>2500 ||
               timer.Elapsed.TotalSeconds>(command=="send"?8:90))
                return Print(new {id=ticket.Id,state=state=="pending" && command!="result"?"timeout":state,
                    warning="没有可核对的返回值。可用 wait 或 result 复查，不要自动重发。"},2);
            Thread.Sleep(320);
        } while(true);
    }
    static int Run(string[] args) {
        string invalid=Validate(args);
        if(invalid!=null) return Fail(invalid);
        string c=args.Length==0?"help":args[0];
        if(c=="--version") return Print(new {version=Version});
        if(new[]{"help","--help","-h"}.Contains(c)) return Print(new {
            usage="skydive status | run [--url] TASK | send [--url] TASK | prepare [--url] TASK | result ID | wait ID",
            note="仅从本机 Skydive 任务库匹配完成标题。prepare 只生成任务原文，需自行提交。Skydive 有权查看和操作桌面。"
        });
        if(c=="status") { Native.SetProcessDpiAwarenessContext((IntPtr)(-4)); return Status(); }
        Directory.CreateDirectory(Ticket.Root);
        if((File.GetAttributes(Ticket.Root)&FileAttributes.ReparsePoint)!=0) return Fail("需要普通凭据目录。");
        int pid=Native.ClientPid();
        long started=pid==0 ? 0 : Native.Started(pid);
        using(var db=new TaskStore(TaskStore.Locate(pid,new StoreProbe()))) {
            if(c=="result" || c=="wait") {
                var saved=Ticket.Load(args[1]); currentId=saved.Id;
                return Poll(db,saved,c);
            }
            Client client=null;
            if(c!="prepare") {
                Native.SetProcessDpiAwarenessContext((IntPtr)(-4));
                if(pid==0 || started==0 || Native.UIAccess(pid)!=true || !Native.HasDesktop()) return Fail("请打开 Skydive 并检查权限，未派发。");
                client=new Client(pid);
                var s=client.Read();
                if(!s.Ready) return Fail(UiHint(s,true,true)+" 未派发。");
            }
            using(var gate=File.Open(Path.Combine(Ticket.Root,"send.lock"),FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.None)) {
                string request;
                var t=Ticket.Create(args.Last(),db,args.Length==3,out request);
                t.Save(true);
                if(c=="prepare") return Print(new {id=t.Id,state="prepared",request=request});
                currentId=t.Id;
                client.Enter(request,delegate {
                    if(Native.ClientPid()!=pid || Native.Started(pid)!=started || !Native.HasDesktop() ||
                       Ticket.Hash(TaskStore.Locate(pid,new StoreProbe()))!=db.Profile)
                        throw new IOException("Skydive 实例、桌面或任务库已更换，未提交，请检查草稿。");
                });
                return Poll(db,t,c,client);
            }
        }
    }
    [MTAThread]
    public static int Main(string[] args) {
        Console.OutputEncoding=new UTF8Encoding(false);
        try { return Run(args); }
        catch(Exception ex) {
            if(currentId!=null) return Print(new {id=currentId,state="unconfirmed",error=ex.Message},2);
            return Fail(ex.Message);
        }
    }
}
