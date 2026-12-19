using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Web.Script.Serialization;

internal static class Tests {
    static int n;
    static void Check(bool ok,string label) { if(!ok) throw new Exception(label); n++; }
    static void Reject(Action test,string label) {
        try { test(); } catch(InvalidDataException) { n++; return; }
        throw new Exception("expected rejection: "+label);
    }
    static bool Valid(params string[] args) { return Program.Validate(args)==null; }
    static int Main() {
        Console.OutputEncoding=new UTF8Encoding(false);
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
