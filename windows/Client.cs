using System;
using System.Collections.Generic;
using System.Threading;
using System.Runtime.InteropServices;
using UIA;

internal sealed class Snapshot {
    internal string State="unknown";
    internal bool HasDraft, Stopped, Working, Setup, Ambiguous, HasEditor, ReadOnly, Incomplete, Blocked;
    internal bool Foreground, FocusedEditor, InputSite, Paused;
    internal int Windows, Nodes, Editors;
    internal string HResult, FailureStep;
    internal IntPtr Root;
    internal IUIAutomationElement Field, OpenButton;
    internal IUIAutomationValuePattern Value;

    internal void Fault(Exception ex,string step="initialize") {
        bool denied=ex is UnauthorizedAccessException || ex.HResult==unchecked((int)0x80070005);
        if(!Blocked) { HResult="0x"+ex.HResult.ToString("X8"); FailureStep=step; }
        if(denied) Blocked=true; else Incomplete=true;
    }
    internal object Report(bool desktop) {
        return new {state=State,desktop=desktop,foreground=Foreground,windows=Windows,nodes=Nodes,editors=Editors,
            focus=FocusedEditor?"task_text":InputSite?"input_site":"other",blocked=Blocked,hresult=HResult,failed_step=FailureStep,
            open_button=OpenButton!=null,read_only=ReadOnly,incomplete=Incomplete,ambiguous=Ambiguous};
    }
    internal void Classify() {
        State = Setup ? "setup_required" : Paused ? "paused" : Working ? "working" : Stopped ? "active" : Blocked ? "access_denied" :
            Incomplete || Ambiguous ? "unknown" : HasEditor || OpenButton!=null ? "idle" : "controls_unavailable";
    }
    internal bool Ready {
        get { return State=="idle" && !HasDraft && !ReadOnly && (Value!=null || (!HasEditor && OpenButton!=null)); }
    }
}

internal sealed class Client {
    readonly IUIAutomation api=new CUIAutomation8();
    readonly int pid;
    public Client(int id) {
        pid=id;
        var v2=api as IUIAutomation2;
        if (v2!=null) { v2.ConnectionTimeout=1200; v2.TransactionTimeout=1600; }
    }
    internal static bool IsSetup(string title) {
        return String.Equals(title,"Set Up Skydive",StringComparison.OrdinalIgnoreCase) ||
            title=="设置 Skydive" || title=="設定 Skydive";
    }
    static bool IsVisible(IUIAutomationElement e) {
        if (e.CurrentIsOffscreen!=0) return false;
        var rect=e.CurrentBoundingRectangle;
        return rect.right>rect.left && rect.bottom>rect.top;
    }
    internal static bool Editor(int type,string id,string name) {
        return type==50004 && (id=="TaskText" || (String.IsNullOrEmpty(id) &&
            (name=="Control computer" || name=="控制电脑" || name=="控制计算机")));
    }
    internal static bool IsPaused(int type,string id,string name) {
        return (type==50020 && id=="Title" && name.StartsWith("Usage, Paused",StringComparison.OrdinalIgnoreCase)) ||
            (type==50000 && id=="Action" && (name=="Continue" || name=="继续" || name=="繼續"));
    }
    void Inspect(IUIAutomationElement e,IntPtr root,Snapshot s) {
        if(e.CurrentProcessId!=pid || !IsVisible(e)) return;
        string id=e.CurrentAutomationId, name=e.CurrentName??"";
        int type=e.CurrentControlType;
        if(IsPaused(type,id,name)) s.Paused=true;
        if(id=="SavedDraft" && name.Length>0) s.HasDraft=true;
        if(id=="StopHint" || id=="StopAction" || (type==50000 &&
            (id=="Stop" || name=="Stop Skydive" || name=="停止 Skydive"))) s.Stopped=true;
        if(name=="Working" || name=="正在工作" || name=="工作中") s.Working=true;
        if(type==50000 && (id=="Rest" || name=="Control computer" || name=="控制电脑") && e.CurrentIsEnabled!=0) {
            if(s.OpenButton!=null && api.CompareElements(s.OpenButton,e)==0) s.Ambiguous=true;
            else if(e.GetCurrentPattern(10000) is IUIAutomationInvokePattern) s.OpenButton=e;
        }
        if(!Editor(type,id,name) || e.CurrentIsPassword!=0) return;
        if(s.Field!=null) {
            if(api.CompareElements(s.Field,e)==0) { s.Editors++; s.Ambiguous=true; }
            return;
        }
        s.Editors++;
        s.HasEditor=true; s.Field=e; s.Root=root;
        s.Value=e.GetCurrentPattern(10002) as IUIAutomationValuePattern;
        s.ReadOnly=e.CurrentIsEnabled==0 || s.Value==null || s.Value.CurrentIsReadOnly!=0;
        if (s.Value!=null && s.Value.CurrentValue!="") s.HasDraft=true;
    }
    IEnumerable<IUIAutomationElement> Nodes(IntPtr root,Snapshot s) {
        if(Native.Pid(root)!=pid) yield break;
        var start=api.ElementFromHandle(root);
        if(start==null || start.CurrentProcessId!=pid) yield break;
        yield return start;
        var children=start.FindAll(TreeScope.TreeScope_Descendants,api.CreateTrueCondition());
        if(children.Length>320) s.Incomplete=true;
        for(int i=0;i<Math.Min(children.Length,320);++i) {
            var e=children.GetElement(i);
            if(e.CurrentProcessId==pid) yield return e;
        }
    }
    internal Snapshot Read() {
        var s=new Snapshot();
        if(pid==0 || !Native.IsOfficial(pid)) { s.State="closed"; return s; }
        var wins=Native.Windows(pid);
        var foreground=Native.GetForegroundWindow();
        s.Foreground=Native.Pid(foreground)==pid;
        foreach (var h in wins) if(IsSetup(Native.Title(h))) {s.Setup=true; s.Classify(); return s;}
        foreach(var h in wins) {
            string cls=Native.Class(h);
            if (cls=="tooltips_class32" || cls=="#32768" || cls=="IME" ||
                cls.StartsWith("OpenAI.Skydive.Taskbar.",StringComparison.Ordinal)) continue;

            if(cls=="OpenAI.Skydive.Overlay") continue;
            string step="tree";
            try {
                s.Windows++;
                foreach(var e in Nodes(h,s)) { s.Nodes++; Inspect(e,h,s); }
                // A WinUI host may expose the focused editor before its descendant tree.
                // A focused InputSite pane alone is never an editable field.
                if(h==foreground && cls=="WinUIDesktopWin32WindowClass") {
                    step="focus";
                    var focus=api.GetFocusedElement();
                    if(focus!=null && focus.CurrentProcessId==pid) {
                        s.InputSite=focus.CurrentClassName=="InputSiteWindowClass";
                        if(focus.CurrentControlType==50004 && focus.CurrentAutomationId=="TaskText" &&
                           focus.CurrentHasKeyboardFocus!=0 && Native.GetForegroundWindow()==h) {
                            Inspect(focus,h,s);
                            s.FocusedEditor=s.Field!=null && api.CompareElements(s.Field,focus)!=0;
                        }
                    }
                }
            } catch (UnauthorizedAccessException ex) { s.Fault(ex,step); }
            catch (COMException ex) { s.Fault(ex,step); }
        }
        s.Classify();
        return s;
    }
    bool Focused(Snapshot s) {
        var focus=api.GetFocusedElement();
        return s.Root!=IntPtr.Zero && Native.GetForegroundWindow()==s.Root && focus!=null && focus.CurrentProcessId==pid && s.Field!=null &&
            s.Field.CurrentHasKeyboardFocus!=0 && api.CompareElements(s.Field,focus)!=0;
    }
    internal void Enter(string text,Action verifyStore) {
        var s=Read();
        if(s.Blocked) throw new InvalidOperationException("Windows 拒绝访问 Skydive 控件，请从有权限的终端运行 skydive status。未派发。");
        if(s.Setup) throw new InvalidOperationException("请先在 Set Up Skydive 窗口完成设置。未派发。");
        if(s.State=="closed") throw new InvalidOperationException("请先从开始菜单打开 Skydive。未派发。");
        if(s.Paused) throw new InvalidOperationException("Skydive 已暂停，请先检查原任务，未派发。");
        if(s.HasDraft) throw new InvalidOperationException("保留了已有草稿，未派发。");
        if(!s.Ready) throw new InvalidOperationException("Skydive 正忙或输入框不可用，请打开 Control computer 并检查 status。未派发。");
        if(s.Field==null) {
            var open=s.OpenButton.GetCurrentPattern(10000) as IUIAutomationInvokePattern;
            if(open==null) throw new InvalidOperationException("请手动展开 Control computer。未派发。");
            open.Invoke();
            for(int i=0;i<25 && s.Field==null;++i) { Thread.Sleep(120); s=Read(); if(s.Stopped || s.Working || s.Paused || s.HasDraft) break; }
        }
        if(!s.Ready || s.Field==null || s.Value==null || s.Value.CurrentValue!="")
            throw new InvalidOperationException("未找到空白的任务输入框，未派发。");
        s.Field.SetFocus();
        Thread.Sleep(180);
        verifyStore();
        s=Read();
        if(!s.Ready || !Focused(s) || s.Value==null || s.Value.CurrentValue!="")
            throw new InvalidOperationException("无法确认空白输入框已聚焦。未派发。");
        s.Value.SetValue(text);
        Thread.Sleep(200);
        verifyStore();
        s=Read();
        if(s.State!="idle" || s.ReadOnly || !Focused(s) || s.Value==null || s.Value.CurrentValue!=text || !Native.Submit(pid,s.Root))
            throw new InvalidOperationException("无法验证草稿、焦点或回车权限。未自动重试，请检查 Skydive 输入框。");
    }
}
