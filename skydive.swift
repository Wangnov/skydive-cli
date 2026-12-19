import AppKit
import ApplicationServices
import Vision

typealias E = AXUIElement
func get(_ e: E, _ key: String) -> AnyObject? {
  var v: CFTypeRef?
  AXUIElementCopyAttributeValue(e, "AX" + key as CFString, &v)
  return v
}
func str(_ e: E, _ k: String) -> String { get(e, k) as? String ?? "" }
func kids(_ e: E, _ k: String = "Children") -> [E] { get(e, k) as? [E] ?? [] }
func label(_ e: E) -> String {
  ["Title", "Description", "Help", "Value", "Identifier"].map { str(e, $0) }.filter { !$0.isEmpty }
    .joined(separator: "|")
}
func finish(_ object: [String: Any], _ code: Int32 = 0) -> Never {
  print(
    String(
      decoding: try! JSONSerialization.data(withJSONObject: object, options: .sortedKeys),
      as: UTF8.self))
  exit(code)
}
func fail(_ reason: String) -> Never { finish(["error": reason], 1) }
// A visible launcher can temporarily expose only its window, without the Instructions field.
// Never toggle Hide Composer to recover: doing so can discard a draft.
enum ComposerStep { case ready, wait, show, raiseLauncher, stop }

func composerStep(
  idle: Bool, hasField: Bool, canShow: Bool, bareLauncher: Bool, attempt: Int,
  triedShow: Bool, triedRaise: Bool
) -> ComposerStep {
  guard idle else { return .stop }
  if hasField { return .ready }
  if canShow && !triedShow { return .show }
  if bareLauncher && attempt >= 6 && !triedRaise { return .raiseLauncher }
  return .wait
}

#if SKYDIVE_TESTS
testComposer()
#else

let args = Array(CommandLine.arguments.dropFirst())
let command = args.first ?? "help"
if command == "--version" { finish(["version": "0.1.2"]) }
if ["help", "--help", "-h"].contains(command) {
  finish([
    "usage":
      "skydive frame BUNDLE_ID|screen TASK | status | send TASK | result ID | wait ID | run TASK",
    "note": "官方客户端可看到并操作当前桌面。frame 返回本机结束画面供验收，run 返回标注 OCR。",
  ])
}
let frame = command == "frame"
guard
  (command == "status" && args.count == 1) || (frame && args.count == 3)
    || (args.count == 2 && ["send", "run", "wait", "result"].contains(command))
else {
  fail("参数错误，请查看 --help")
}
if frame && args[1] != "screen"
  && args[1].range(of: "^[A-Za-z0-9-]+([.][A-Za-z0-9-]+)+\\z", options: .regularExpression) == nil
{
  fail("请指定应用 Bundle ID 或 screen")
}

if ["result", "wait"].contains(command)
  && (args[1].utf8.count != 8
    || args[1].range(of: "^ZK[0-9]{6}$", options: .regularExpression) == nil)
{
  fail("无效任务编号")
}
if ["send", "run", "frame"].contains(command) {
  let task = args.last!
  guard !task.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty, task.utf16.count <= 800,
    task.rangeOfCharacter(from: .controlCharacters.union(.newlines)) == nil
  else { fail("请输入单行任务，最长 800 个 UTF-16 单元") }
}
guard AXIsProcessTrusted() else { fail("需要辅助功能权限") }
let apps = NSRunningApplication.runningApplications(withBundleIdentifier: "com.openai.sky.dive")
guard apps.count == 1 else { fail("请先在 ChatGPT 中打开 Skydive，确保只有一个实例") }
let app = AXUIElementCreateApplication(apps.first!.processIdentifier)
guard let menu = get(app, "MenuBar") else { fail("菜单不可用") }
let bar = menu as! E
func menus() -> [E] {
  kids(bar).filter { str($0, "Title") == "Session" }.flatMap { kids($0) }.flatMap { kids($0) }
}
func press(_ e: E) -> Bool { AXUIElementPerformAction(e, "AXPress" as CFString) == .success }
func tree(_ e: E, _ d: Int = 0) -> [E] { [e] + (d < 9 ? kids(e).flatMap { tree($0, d + 1) } : []) }
func nodes() -> [E] { kids(app, "Windows").flatMap { tree($0) } }
func isComposer(_ element: E) -> Bool {
  str(element, "Role") == "AXTextArea" && str(element, "Description") == "Instructions"
}

func launcher() -> E? {
  let matches = kids(app, "Windows").filter { str($0, "Title") == "Skydive Launcher" }
  return matches.count == 1 ? matches[0] : nil
}

// SwiftUI can return an empty AXWindow while a scoped hit test already exposes its controls.
// Only query the owning app. No mouse events, menu toggles, or synthetic input here.
func fieldAtLauncher() -> E? {
  guard CGPreflightScreenCaptureAccess(),
    let windows = CGWindowListCopyWindowInfo([.optionOnScreenOnly], 0) as? [[String: Any]]
  else { return nil }
  let pid = apps[0].processIdentifier
  let matches = windows.filter {
    $0["kCGWindowOwnerPID"] as? Int32 == pid
      && $0["kCGWindowName"] as? String == "Skydive Launcher"
  }
  guard matches.count == 1, let bounds = matches[0]["kCGWindowBounds"] as? NSDictionary,
    let rect = CGRect(dictionaryRepresentation: bounds), !rect.isEmpty
  else { return nil }
  var hit: E?
  var owner: pid_t = 0
  guard AXUIElementCopyElementAtPosition(app, Float(rect.midX), Float(rect.midY), &hit) == .success,
    let hit, AXUIElementGetPid(hit, &owner) == .success, owner == pid,
    let input = tree(hit).first(where: isComposer),
    AXUIElementGetPid(input, &owner) == .success, owner == pid
  else { return nil }
  return input
}

func field() -> E? {
  nodes().first(where: isComposer) ?? fieldAtLauncher()
}

func submitKey() {
  for down in [true, false] {
    let ev = CGEvent(keyboardEventSource: nil, virtualKey: 36, keyDown: down)!
    ev.flags = []
    ev.postToPid(apps[0].processIdentifier)
  }
}
func typeText(_ text: String) {
  let u = Array(text.utf16)
  var i = 0
  while i < u.count {
    var end = min(i + 16, u.count)
    if end < u.count && (0xD800...0xDBFF).contains(u[end - 1]) { end -= 1 }
    let part = Array(u[i..<end])
    i = end
    for down in [true, false] {
      let e = CGEvent(keyboardEventSource: nil, virtualKey: 0, keyDown: down)!
      e.flags = []
      if down { e.keyboardSetUnicodeString(stringLength: part.count, unicodeString: part) }
      e.postToPid(apps[0].processIdentifier)
    }
    usleep(25000)
  }
}
func state() -> String {
  let ns = nodes()
  if ns.contains(where: { str($0, "Role") == "AXUnknown" && label($0) == "Working" }) {
    return "working"
  }
  guard let stop = menus().first(where: { str($0, "Title") == "Stop Skydive" }),
    let enabled = get(stop, "Enabled") as? Bool
  else { return "unknown" }
  return enabled ? "active" : "idle"
}
if command == "status" {
  finish([
    "state": state(), "composer": field() != nil, "screen_access": CGPreflightScreenCaptureAccess(),
  ])
}
guard CGPreflightScreenCaptureAccess() else { fail("读取浮层需要屏幕录制权限") }
let fm = FileManager.default
let dir = fm.homeDirectoryForCurrentUser.appendingPathComponent(
  "Library/Application Support/SkydiveAXCLI")
do {
  try fm.createDirectory(
    at: dir, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700])
  let attributes = try fm.attributesOfItem(atPath: dir.path)
  guard attributes[.type] as? FileAttributeType == .typeDirectory,
    attributes[.ownerAccountID] as? UInt32 == getuid(),
    attributes[.posixPermissions] as? Int == 0o700
  else { fail("缓存目录须归当前用户所有，权限为 0700") }
} catch { fail("无法创建或读取缓存目录") }
umask(0o077)

func send(_ task: String) -> String {
  let lock = open(
    dir.appendingPathComponent("send.lock").path, O_RDWR | O_CREAT | O_NOFOLLOW | O_CLOEXEC, 0o600)
  guard lock >= 0, flock(lock, LOCK_EX | LOCK_NB) == 0 else { fail("有其他进程正在派发") }
  // 同步任务持锁至进程结束，避免截图前被第二条指令覆盖。
  defer { if command == "send" { close(lock) } }
  var triedShow = false
  var triedRaise = false
  opening: for attempt in 0..<40 {
    let show = menus().first {
      str($0, "Title") == "Show Composer" && get($0, "Enabled") as? Bool == true
    }
    let bare = attempt >= 6 && !triedRaise ? launcher() : nil
    switch composerStep(
      idle: state() == "idle", hasField: field() != nil, canShow: show != nil,
      bareLauncher: bare.map { kids($0).isEmpty } ?? false,
      attempt: attempt, triedShow: triedShow, triedRaise: triedRaise)
    {
    case .stop: fail("客户端忙或状态未知，未派发")
    case .ready: break opening
    case .wait: break
    case .show:
      triedShow = true
      if let show, str(show, "Title") == "Show Composer" { _ = press(show) }
    case .raiseLauncher:
      triedRaise = true
      if let bare { AXUIElementPerformAction(bare, "AXRaise" as CFString) }
    }
    usleep(100000)
  }
  guard field() != nil else {
    fail("未检测到 Instructions 输入框，请点开 Skydive 的 Control computer 后重试，未派发")
  }
  if triedShow || triedRaise { usleep(300000) }
  guard let input = field(), get(input, "Value") as? String == "", state() == "idle"
  else { fail("已有草稿或客户端状态变化，未派发") }
  if get(input, "Focused") as? Bool == false {
    AXUIElementSetAttributeValue(input, "AXFocused" as CFString, kCFBooleanTrue)
    for _ in 0..<10 {
      usleep(50000)
      if get(input, "Focused") as? Bool == true { break }
    }
  }
  guard let e = field(), (get(e, "Value") as? String) == "", get(e, "Focused") as? Bool == true,
    state() == "idle"
  else { fail("输入框未聚焦、已有草稿或正在工作") }
  var id: String
  repeat {
    id = "ZK" + String(Int.random(in: 100000...999999))
  } while fm.fileExists(atPath: dir.appendingPathComponent(id).path)
    || fm.fileExists(atPath: dir.appendingPathComponent(id + ".png").path)
  let text =
    frame
    ? task + " 完成后保留目标窗口及可见结果，直接结束，不要画标注。"
    : task + " 完成后必须用屏幕文字标注显示结果，只画一行，格式为 " + id + " 加空格和简短结果，勿复述问题。"
  typeText(text)
  usleep(200000)
  guard state() == "idle", str(e, "Value") == text, get(e, "Focused") as? Bool == true else {
    fail("输入校验失败，未按回车，请检查草稿")
  }
  submitKey()
  for _ in 0..<40 {
    usleep(100000)
    if state() == "working" { return id }
  }
  finish(["id": id, "state": "unconfirmed", "warning": "已按回车，未观察到 Working，请勿自动重发"], 2)
}
func readLabel(_ id: String) -> String? {
  let ws = CGWindowListCopyWindowInfo([.optionOnScreenOnly], 0) as? [[String: Any]] ?? []
  for w in ws
  where w["kCGWindowOwnerPID"] as? Int32 == apps[0].processIdentifier
    && w["kCGWindowLayer"] as? Int == 102
  {
    guard let num = w["kCGWindowNumber"] as? Int else { continue }
    let url = dir.appendingPathComponent(UUID().uuidString + ".png")
    defer { try? fm.removeItem(at: url) }
    let proc = Process()
    proc.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture")
    proc.arguments = ["-x", "-o", "-l\(num)", url.path]
    proc.standardError = FileHandle.nullDevice
    do {
      try proc.run()
      proc.waitUntilExit()
      guard proc.terminationStatus == 0 else { continue }
      let req = VNRecognizeTextRequest()
      req.recognitionLanguages = ["zh-Hans", "en-US"]
      req.usesLanguageCorrection = false
      try VNImageRequestHandler(url: url).perform([req])
      for obs in req.results ?? [] {
        guard let line = obs.topCandidates(1).first?.string else { continue }
        let raw = line.trimmingCharacters(in: .whitespaces)
        if raw.hasPrefix(id) {
          let answer = String(raw.dropFirst(id.count)).trimmingCharacters(
            in: CharacterSet(charactersIn: " :："))
          if !answer.isEmpty { return answer }
        }
      }
    } catch { continue }
  }
  return nil
}
func capture(_ id: String) -> Never {
  let target = args[1]
  var opts = ["-x", "-o"]
  if target == "screen" {
    opts.append("-m")
  } else {
    let pids = Set(
      NSRunningApplication.runningApplications(withBundleIdentifier: target).map {
        $0.processIdentifier
      })
    let windows = CGWindowListCopyWindowInfo([.optionOnScreenOnly], 0) as? [[String: Any]] ?? []
    guard
      let w = windows.first(where: {
        pids.contains($0["kCGWindowOwnerPID"] as? Int32 ?? -1) && $0["kCGWindowLayer"] as? Int == 0
      }), let num = w["kCGWindowNumber"] as? Int
    else { finish(["id": id, "state": "window_unavailable", "target": target], 2) }
    opts.append("-l" + String(num))
  }
  let url = dir.appendingPathComponent(id + ".png")
  let tmp = dir.appendingPathComponent(UUID().uuidString + ".png")
  let process = Process()
  process.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture")
  process.arguments = opts + [tmp.path]
  do {
    try process.run()
    process.waitUntilExit()
    guard process.terminationStatus == 0, NSImage(contentsOf: tmp) != nil, state() == "idle" else {
      throw CocoaError(.fileReadUnknown)
    }
    try fm.moveItem(at: tmp, to: url)
    finish([
      "id": id, "state": "frame_ready", "path": url.path, "target": target,
      "source": "macos_snapshot",
    ])
  } catch {
    try? fm.removeItem(at: tmp)
    finish(["id": id, "state": "capture_failed"], 2)
  }
}
let sending = frame || ["send", "run"].contains(command)
let id = sending ? send(args.last!) : args[1]
guard id.range(of: "^ZK[0-9]{6}$", options: .regularExpression) != nil, id.utf8.count == 8 else {
  fail("无效任务编号")
}
let png = dir.appendingPathComponent(id + ".png")
if !sending && fm.fileExists(atPath: png.path) {
  finish(["id": id, "state": "frame_ready", "path": png.path, "source": "cached_snapshot"])
}
let cache = dir.appendingPathComponent(id)
if !sending, let prior = try? String(contentsOf: cache, encoding: .utf8), !prior.isEmpty {
  finish(["id": id, "state": "result", "text": prior, "source": "cached_overlay_ocr"])
}
if command == "send" { finish(["id": id, "state": "working"]) }
let until = ProcessInfo.processInfo.systemUptime + 90
repeat {
  let s = state()
  if frame && s == "idle" {
    usleep(650000)
    if state() == "idle" { capture(id) }
  }
  if !frame, s == "idle", let answer = readLabel(id) {
    _ = fm.createFile(
      atPath: cache.path, contents: Data(answer.utf8), attributes: [.posixPermissions: 0o600])
    finish(["id": id, "state": "result", "text": answer, "source": "overlay_ocr"])
  }
  if command == "result" { finish(["id": id, "state": s == "idle" ? "not_found" : s], 2) }
  usleep(500000)
} while ProcessInfo.processInfo.systemUptime < until
finish(["id": id, "state": "timeout"], 2)
#endif
