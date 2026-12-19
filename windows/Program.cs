using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;

internal static class Program {
    const string Version="0.2.0";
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
    static int Status() {
        bool store=false; string dbError=null;
        try { using(var db=new TaskStore(TaskStore.Locate())) { db.HighWater(); store=true; } }
        catch(Exception ex) { dbError=ex.Message; }
        int pid=Native.ClientPid();
        bool? access=pid==0 ? null : Native.UIAccess(pid);
        var s=new Client(pid).Read();
        bool ready=store && s.Ready && access==true && Native.HasDesktop();
        string hint= !store ? dbError : s.Setup ? "先在 Set Up Skydive 窗口完成设置。" :
            pid==0 ? "请从开始菜单打开 Skydive。" : access==false ? "Skydive 没有 UIAccess。" :
            s.HasDraft ? "检测到已有草稿，CLI 不会覆盖。" : s.Blocked ?
            "可用 prepare 和 wait 手动派发。自动派发需要在有权访问 Skydive 的终端运行。" :
            s.State=="working" || s.State=="active" ? "请等待当前任务结束。" :
            !ready ? "请展开 Control computer。也可以用 prepare 和 wait。" : null;
        return Print(new {state=s.State,composer=s.HasEditor,ui_access=access,ready=ready,
            result_store=store,source="skydive_task_title",draft=s.HasDraft,hint=hint});
    }
    static int Poll(TaskStore db,Ticket ticket,string command) {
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
        using(var db=new TaskStore(TaskStore.Locate())) {
            if(c=="result" || c=="wait") {
                var saved=Ticket.Load(args[1]); currentId=saved.Id;
                return Poll(db,saved,c);
            }
            Client client=null;
            if(c!="prepare") {
                Native.SetProcessDpiAwarenessContext((IntPtr)(-4));
                int pid=Native.ClientPid();
                if(pid==0 || Native.UIAccess(pid)!=true || !Native.HasDesktop()) return Fail("请打开 Skydive 并检查权限，未派发。");
                client=new Client(pid);
                var s=client.Read();
                if(!s.Ready) return Fail(s.HasDraft?"已保留现有草稿，未派发。":"无法确认输入框就绪。请运行 status 或使用 prepare。未派发。");
            }
            using(var gate=File.Open(Path.Combine(Ticket.Root,"send.lock"),FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.None)) {
                string request;
                var t=Ticket.Create(args.Last(),db,args.Length==3,out request);
                t.Save(true);
                if(c=="prepare") return Print(new {id=t.Id,state="prepared",request=request});
                currentId=t.Id;
                client.Enter(request);
                return Poll(db,t,c);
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
