using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Web.Script.Serialization;
using System.Runtime.InteropServices;

internal static class Tests {
    // Only the test executable creates a synthetic database. The shipping
    // client has no writable connection or sqlite3_exec entry point.
    [DllImport("winsqlite3.dll",CallingConvention=CallingConvention.Cdecl)]
    static extern int sqlite3_open_v2(byte[] path,out IntPtr db,int flags,IntPtr vfs);
    [DllImport("winsqlite3.dll",CallingConvention=CallingConvention.Cdecl)]
    static extern int sqlite3_exec(IntPtr db,byte[] sql,IntPtr callback,IntPtr context,IntPtr error);
    [DllImport("winsqlite3.dll",CallingConvention=CallingConvention.Cdecl)]
    static extern int sqlite3_close(IntPtr db);
    static void Sql(IntPtr db,string command) {
        int rc=sqlite3_exec(db,Encoding.UTF8.GetBytes(command+"\0"),IntPtr.Zero,IntPtr.Zero,IntPtr.Zero);
        if(rc!=0) throw new Exception("fixture SQL failed: "+rc);
    }
    static void DatabaseTest() {
        var path=Path.Combine(Path.GetTempPath(),"skydive-test-"+Guid.NewGuid().ToString("N")+".sqlite3");
        IntPtr writer;
        Check(sqlite3_open_v2(Encoding.UTF8.GetBytes(path+"\0"),out writer,6,IntPtr.Zero)==0,"temporary DB");
        try {
            Sql(writer,"PRAGMA journal_mode=WAL; PRAGMA user_version=4; CREATE TABLE tasks(id INTEGER PRIMARY KEY,record BLOB NOT NULL); INSERT INTO tasks VALUES(1,x'00')");
            using(var store=new TaskStore(path)) {
                string request;
                var ticket=Ticket.Create("返回链接",store,true,out request);
                Check(ticket.Before==1,"high-water id");
                var profile=ticket.Profile;
                ticket.Profile="other";
                try { store.Read(ticket); throw new Exception("accepted different profile"); }
                catch(IOException) { n++; }
                ticket.Profile=profile;
                Sql(writer,"INSERT INTO tasks VALUES(2,x'00')");
                Check(store.Read(ticket).Count==0,"skip unrelated records");
                string url="https://example.invalid/Ili%2Fa?url=Az#X";
                var row=new TaskRow {id=3,source="typed",request=request,submission_id=Guid.NewGuid().ToString(),
                    state="done",title="OK "+url+" "+ticket.Tag};
                string data=BitConverter.ToString(Encoding.UTF8.GetBytes(new JavaScriptSerializer().Serialize(row))).Replace("-","");
                Sql(writer,"INSERT INTO tasks VALUES(3,x'"+data+"')");
                var record=ticket.Match(store.Read(ticket));
                string answer;
                Check(record!=null && ticket.Decode(record,out answer)=="result" && answer==url,"read-only WAL match");
            }
        } finally {
            sqlite3_close(writer);
            foreach(var suffix in new[]{"","-wal","-shm"}) File.Delete(path+suffix);
        }
    }
    static void StoreTests() {
        string[] files={"a","b"};
        var probe=new StoreProbe();
        Check(probe.Select(files,x=>true,x=>x=="b")=="b" && probe.Matched==1 && probe.LiveFiles==2,
            "select by process, not enumeration order or stale WAL files");
        Check(new StoreProbe().Select(new[]{"a"},x=>true,null)=="a","single profile compatibility");
        Check(new StoreProbe().Select(files,x=>x=="b",x=>x=="b")=="b","one active pair");
        StoreReject("missing",new string[0],x=>true,x=>true);
        StoreReject("inactive",files,x=>false,x=>true);
        StoreReject("no_match",files,x=>true,x=>false);
        StoreReject("no_match",files,x=>x=="b",x=>x=="a");
        StoreReject("ambiguous",files,x=>true,x=>true);
        StoreReject("client_required",files,x=>true,null);
        StoreReject("probe_failed",files,x=>true,x=>{
            if(x=="b") throw new System.ComponentModel.Win32Exception(5);
            return true;
        });
        var owner=new FileOwners.Identity {Pid=12,Low=0xabcdef12,High=0x01234567};
        long created=0x01234567abcdef12;
        Check(owner.Matches(12,created) && !owner.Matches(13,created) &&
            !owner.Matches(12,created+1) && !owner.Matches(12,created+(1L<<32)), "PID and full FILETIME");
        var file=Path.GetTempFileName();
        var other=Path.GetTempFileName();
        try {
            int pid;
            using(var self=System.Diagnostics.Process.GetCurrentProcess()) pid=self.Id;
            long start=Native.Started(pid);
            using(var fs=File.Open(file,FileMode.Open,FileAccess.Read,FileShare.ReadWrite)) {
                Check(FileOwners.HeldBy(file,pid,start),"Restart Manager finds held file");
                Check(!FileOwners.HeldBy(file,pid,start-1),"reject PID reuse");
                var pair=new[]{other,file};
                Func<string,bool> owns=x=>FileOwners.HeldBy(x,pid,start);
                Check(new StoreProbe().Select(pair,x=>true,owns)==file,"one real holder");
                using(var second=File.OpenRead(other)) StoreReject("ambiguous",pair,x=>true,owns);
            }
            Check(!FileOwners.HeldBy(file,pid,start),"released file not active");
        } finally { File.Delete(file); File.Delete(other); }
    }
    static void StoreReject(string reason,string[] files,Func<string,bool> live,Func<string,bool> owns) {
        var probe=new StoreProbe();
        try { probe.Select(files,live,owns); }
        catch(IOException) { Check(probe.Reason==reason,"store reason "+reason); return; }
        throw new Exception("expected rejection: "+reason);
    }
    static void UiTests() {
        var s=new Snapshot {Nodes=1,Windows=1,Foreground=true,InputSite=true};
        s.Classify();
        Check(!s.Ready && s.State=="controls_unavailable" && !s.Blocked && s.HResult==null,"pane alone is not denial");
        Check(Program.UiHint(s,true,true).Contains("TaskText"),"focused container guidance");
        Check(!Client.Editor(50033,"TaskText","Control computer") && !Client.Editor(50004,"Other","Control computer"),
            "reject unrelated control and conflicting ID");
        Check(Client.Editor(50004,"","控制电脑"),"localized fallback");
        s.Fault(new COMException("test",unchecked((int)0x80070005)),"tree");
        s.Classify();
        Check(!s.Ready && s.State=="access_denied" && s.HResult=="0x80070005" && s.FailureStep=="tree","actual denial");
        s=new Snapshot();
        s.Fault(new COMException("test",unchecked((int)0x80040201)),"focus");
        s.Classify();
        Check(!s.Ready && !s.Blocked && s.Incomplete && s.State=="unknown","transient UIA failure");
        s=new Snapshot {Ambiguous=true,HasEditor=true}; s.Classify();
        Check(!s.Ready && s.State=="unknown","ambiguous controls");
        s=new Snapshot {HasEditor=true,ReadOnly=true}; s.Classify();
        Check(!s.Ready && Program.UiHint(s,true,true).Contains("不可写"),"read-only editor");
        s=new Snapshot {HasEditor=true,HasDraft=true}; s.Classify();
        Check(!s.Ready && Program.UiHint(s,true,true).Contains("草稿"),"draft protected");
        s=new Snapshot {HasEditor=true,Paused=Client.IsPaused(50020,"Title","Usage, Paused · remaining")};
        s.Classify();
        Check(s.State=="paused" && !s.Ready && Client.IsPaused(50000,"Action","Continue") &&
            !Client.IsPaused(50004,"TaskText","Continue"),"pause overrides idle");
    }
    static int n;
    static void Check(bool ok,string label) { if(!ok) throw new Exception(label); n++; }
    static void Reject(Action test,string label) {
        try { test(); } catch(InvalidDataException) { n++; return; }
        throw new Exception("expected rejection: "+label);
    }
    static bool Valid(params string[] args) { return Program.Validate(args)==null; }
    static int Main() {
        Console.OutputEncoding=new UTF8Encoding(false);
        StoreTests();
        UiTests();
        DatabaseTest();
        Check(Valid("status") && Valid("--version") && Valid("--help"),"basic");
        Check(!Valid("status","extra") && !Valid("nope") && !Valid("run"),"arguments");
        Check(!Valid("result","../secret") && !Valid("wait","ZK12345A"),"bad ID");
        Check(Valid("result","ZK123456") && !Valid("result","ZK123456\n"),"exact ID");
        Check(!Valid("frame","screen","abc") && !Valid("run","--ocr","task"),"no optical fallback");
        Check(!Valid("run","a\nb") && !Valid("run"," ") && !Valid("send","a\u2028b"),"multiline");
        Check(!Valid("send",new String('A',799)+"😀") && Valid("send",new String('A',798)+"😀"),"UTF-16");
        Check(Valid("run","--url","x") && Valid("prepare","--url","x"),"url syntax");
        Check(Client.IsSetup("Set Up Skydive") && !Client.IsSetup("Skydive"),"setup");
        Check(Client.Editor(50004,"TaskText","") && !Client.Editor(50000,"TaskText",""),"composer");
        var snap=new Snapshot {HasEditor=true,Blocked=true};
        snap.Classify(); Check(!snap.Ready && snap.State=="access_denied","access");
        snap.Blocked=false; snap.Stopped=true; snap.Classify(); Check(!snap.Ready && snap.State=="active","busy");
        var ticket=new Ticket {Id="ZK123456",Before=7,RequestHash=Ticket.Hash("hello"),Tag="6AF472134C5846A0",Url=true};
        var row=new TaskRow {id=8,request="hello",submission_id=Guid.NewGuid().ToString(),source="typed",state="done"};
        var json=new JavaScriptSerializer();
        var parsed=json.Deserialize<TaskRow>(json.Serialize(row));
        Check(ticket.Match(new[]{parsed}).id==8,"match");
        Reject(()=>ticket.Match(new[]{row,row}),"duplicate");
        row.id=7; Check(ticket.Match(new[]{row})==null,"old record"); row.id=8;
        row.source="voice"; Reject(()=>ticket.Match(new[]{row}),"wrong source"); row.source="typed";
        row.request="Hello"; Check(ticket.Match(new[]{row})==null,"request changed"); row.request="hello";
        ticket.Row=row.id; ticket.Submission=row.submission_id;
        row.id=9; Reject(()=>ticket.Match(new[]{row}),"task changed"); row.id=8;
        row.submission_id=Guid.NewGuid().ToString(); Reject(()=>ticket.Match(new[]{row}),"submission changed");
        row.submission_id=ticket.Submission;
        string value="https://example.invalid/Iil1lI/0O?q=llII%2Fa&v=+ix#X",actual;
        row.title="OK "+value+" "+ticket.Tag;
        Check(ticket.Decode(row,out actual)=="result" && actual==value,"verbatim URL");
        row.state="active"; Check(ticket.Decode(row,out actual)=="pending" && actual==null,"unfinished");
        row.state="done"; row.reason="cancelled"; Check(ticket.Decode(row,out actual)=="failed","cancelled");
        row.reason=null;
        foreach(var title in new[]{null,"","OK "+value,"OK "+value+" "+ticket.Tag.Substring(0,15),
            "OK "+value+" "+ticket.Tag+"\n","OK abc "+ticket.Tag,"OK <answer> "+ticket.Tag,"OK a b "+ticket.Tag}) {
            row.title=title;
            Check(ticket.Decode(row,out actual)=="unverified" && actual==null,"invalid response");
        }
        row.title="NO 无法完成 "+ticket.Tag;
        Check(ticket.Decode(row,out actual)=="failed" && actual=="无法完成","failure");
        ticket.Url=false;
        row.title="OK 文本 Il1i 🙂 "+ticket.Tag;
        Check(ticket.Decode(row,out actual)=="result" && actual=="文本 Il1i 🙂","Unicode");
        Console.WriteLine(n+" tests passed. No desktop task submitted.");
        return 0;
    }
}
