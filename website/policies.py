"""Static project policies. Each edition works without JavaScript."""
from html import escape
from pathlib import Path

from seo import PAGES, REPO, SITE

DATE = '2027-01-02'
TITLES = {
    'privacy': {'en': 'Privacy policy', 'zh-CN': '隐私政策'},
    'signing': {'en': 'Code signing policy', 'zh-CN': '代码签名政策'},
}
MAC = '~/Library/Application Support/SkydiveAXCLI/tickets-v1/'
WIN = r'%LOCALAPPDATA%\SkydiveAXCLI\tickets-v1'
OPENAI = 'https://openai.com/policies/privacy-policy/'
CLOUD = 'https://www.cloudflare.com/privacypolicy/'
GITHUB = 'https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement'


def privacy(en):
    if en:
        return [
            ('overview', 'Scope', 'Wangnov maintains Skydive CLI, an independent open source project. This policy covers the CLI, its optional agent skill and skydivecli.com. The CLI has no built-in telemetry. It does not upload your tasks, replies or screenshots to the maintainer.'),
            ('tasks', 'When you run a command',
             'The CLI uses macOS Accessibility or Windows UI Automation to inspect the Skydive window, check its state and submit a request. This can involve reading control labels and the input field, including an existing draft. It does not read your login tokens.',
             'To match a reply, the CLI opens the official client’s local task database read-only. It can read task text, titles, status, identifiers and failure details. On macOS, the CLI uses the system’s <code>lsof</code> tool to list paths open in the Skydive process. On Windows, it may check which process holds a database open using the process ID and start time.',
             '<code>prepare</code> prints a request for you to submit. Other commands can return replies, links, local file paths or diagnostic details. Your shell or agent may retain inputs and outputs, including in history or logs.'),
            ('services', 'What leaves your device',
             f'When a task is submitted, the official Skydive client receives the instruction. Skydive can see and operate the desktop. OpenAI processes information according to its <a href="{OPENAI}">privacy policy</a> and your account settings. Close sensitive windows before starting a task.',
             'The skill is a set of instructions for your agent. Your agent may send prompts, command results or images it opens to its provider. Review its permissions and data settings before sharing private material.'),
            ('files', 'Files on your computer',
             'To look up a task later, the CLI saves a ticket containing identifiers, a random marker, SHA-256 hashes of the request and database identity, and matching metadata. Tickets omit the full request and reply. macOS uses account-restricted files. Windows protects ticket contents with the current user’s Data Protection API.',
             'Only the macOS <code>frame</code> command takes a screenshot. It sends a new task and can save a local PNG of the requested window. The explicit <code>screen</code> target captures the main display. If a window is missing, the CLI stops without capturing the display. Windows has no frame capture.'),
            ('delete', 'Retention and deletion',
             f'Tickets and any PNG files stay on your computer until removed. The CLI does not expire them automatically. On macOS, look in <code>{MAC}</code> and on Windows in <code>{WIN}</code>.',
             'After the task and CLI commands have finished, look for the ticket’s <code>id</code> (ZK followed by six digits). Remove only the matching files, <code>.json</code> and any <code>.png</code> on macOS, or <code>.bin</code> on Windows. Removing the ticket prevents future lookups by that ID. Removing the CLI does not clear the official app’s history, agent logs or backups. Manage those separately in the respective products.',
             'You can stop using the CLI, remove the skill and revoke macOS Accessibility or Screen Recording permissions in System Settings.'),
            ('site', 'Website and downloads',
             f'<a href="{CLOUD}">Cloudflare</a> serves this website and may process IP addresses, request URLs, browser information and timestamps for delivery and security. The site uses no third-party analytics scripts. It checks platform information locally to suggest a download. Its copy buttons write the displayed text to your clipboard.',
             f'<a href="{GITHUB}">GitHub</a> and package registries handle their own download requests under their respective policies. The CLI does not report your usage to these services.'),
            ('contact', 'Questions and changes',
             f'For general questions, contact <a href="{REPO}/issues">Wangnov through GitHub Issues</a>. Issues are public. Leave out personal data, task text, screenshots, local paths and credentials. Changes to this policy appear here with a new date.'),
        ]
    return [
        ('overview', '适用范围', 'Wangnov 维护的 Skydive CLI 是独立开源项目。本政策适用于命令行工具、可选的 Agent Skill 和 skydivecli.com。CLI 不内置使用统计，也不会把任务、回复或截图上传给项目维护者。'),
        ('tasks', '运行命令时',
         'CLI 通过 macOS 辅助功能或 Windows UI Automation 检查 Skydive 窗口状态并提交请求。检查时可能读取控件标签和输入框内容，包括已有草稿。CLI 不读取登录令牌。',
         '为核对回执，CLI 以只读方式打开官方客户端的本地任务库，可能读取任务文本、标题、状态、编号和失败原因。macOS 版使用系统工具 <code>lsof</code> 列出 Skydive 进程打开的文件路径。Windows 版还可能通过进程编号和启动时间，判断哪个进程正在使用任务库。',
         '<code>prepare</code> 会输出一条供你手动提交的请求。其他命令可能返回回复、链接、本地路径或诊断信息。终端或 Agent 可能将命令和输出保存在历史记录或日志中。'),
        ('services', '哪些信息可能离开设备',
         f'提交任务时，官方 Skydive 客户端会收到指令。Skydive 能查看和操作桌面。OpenAI 按其<a href="{OPENAI}">隐私政策</a>和你的账号设置处理信息。开始前请收起敏感窗口。',
         'Skill 是给 Agent 的操作说明。你使用的 Agent 可能把提示词、命令输出或打开的图片发送给其服务提供方。处理隐私信息前，请检查 Agent 的权限和数据设置。'),
        ('files', '电脑上保存的文件',
         '为了能按编号找回结果，CLI 在本机保存任务票据。其中包含编号、随机标记、请求和任务库标识各自的 SHA-256 哈希值等匹配信息，不含完整请求和回复。macOS 通过文件权限限制访问，Windows 使用当前用户的数据保护 API 保护票据内容。',
         'CLI 只在 macOS 上调用 <code>frame</code> 时截图。该命令会派发新任务，可将指定窗口保存为本机 PNG。只有显式指定 <code>screen</code> 才截取主屏。找不到窗口时，CLI 停止截图，不会改截主屏。Windows 版不提供截图功能。'),
        ('delete', '保留期限和删除方法',
         f'任务票据和 PNG 保存在本机，不会自动过期。macOS 目录是 <code>{MAC}</code>。Windows 目录是 <code>{WIN}</code>。',
         '任务和相关命令都结束后，查找票据的 <code>id</code>（ZK 后跟六位数字）。只删除以这个编号命名的文件。macOS 上是 <code>.json</code> 和可能存在的 <code>.png</code>，Windows 上是 <code>.bin</code>。删除票据后，CLI 无法再按该编号查找结果。卸载 CLI 不会清除官方客户端历史、Agent 日志或备份，这些记录需要在相应产品中另行管理。',
         '你可以停用 CLI、移除 Skill，并在 macOS 系统设置中撤销辅助功能或录屏权限。'),
        ('site', '访问网站和下载安装包',
         f'网站由 <a href="{CLOUD}">Cloudflare</a> 提供服务。为传输网页和保护站点，Cloudflare 可能处理 IP 地址、请求网址、浏览器信息和时间。网站不加载第三方统计脚本，在浏览器本地判断平台并推荐下载。点击复制按钮会把显示的文字写入剪贴板。',
         f'<a href="{GITHUB}">GitHub</a> 和各软件包仓库按照各自的政策处理下载请求。CLI 不向这些服务上报使用情况。'),
        ('contact', '问题反馈和政策变更',
         f'如有一般性问题，可通过 <a href="{REPO}/issues">GitHub Issues 联系 Wangnov</a>。这里是公开页面，请勿提交个人信息、任务原文、截图、本地路径或登录凭证。政策有变更时，我们会在本页更新内容和日期。'),
    ]


def signing(en):
    checks = r'''<pre><code>Get-AuthenticodeSignature -FilePath .\skydive.exe |
  Format-List Status, SignerCertificate, TimeStamperCertificate
Get-AuthenticodeSignature -FilePath .\install.ps1 |
  Format-List Status, SignerCertificate, TimeStamperCertificate</code></pre>'''
    credit = ('<a href="https://signpath.io/">SignPath.io</a>', '<a href="https://signpath.org/">SignPath Foundation</a>')
    if en:
        return [
            ('status', 'Windows release status',
             f'The executable and PowerShell installer in <a href="{REPO}/releases/tag/v0.3.1">v0.3.1</a> are unsigned. The Windows programs bundled in npm and PyPI use the same executable. Cargo builds locally from source.',
             f'We are seeking free code signing through SignPath Foundation. No signed release has been published. Track progress in <a href="{REPO}/issues/3">issue #3</a>. Keep Smart App Control and other security protections enabled.',
             'The proposed signing process covers Windows only. The macOS v0.3.1 binary has an ad hoc signature without a Developer ID publisher identity.'),
            ('verify', 'Check before running',
             'Compare the archive’s SHA-256 digest with <code>SHA256SUMS</code> on the same release. A matching digest confirms that the contents match the published checksum. To check the publisher, open PowerShell in the extracted Windows folder and run these commands without starting either file.',
             checks,
             'Expect <code>NotSigned</code> for v0.3.1. For a future signed release, check for <code>Valid</code>, inspect the timestamp and compare the certificate subject with the publisher in that release’s notes. Stop if the signature is missing, invalid or unexpected.'),
            ('process', 'Who can approve a signature',
             f'<a href="https://github.com/Wangnov">Wangnov</a> is the project’s committer, reviewer of external contributions and proposed signing request approver. The proposed process requires a traceable GitHub Actions build, multi-factor authentication on members’ GitHub and SignPath accounts and manual approval for each signing request.',
             f'If the application is approved, the attribution for covered releases will be “Free code signing provided by {credit[0]}, certificate by {credit[1]}”. The Foundation would be the named publisher on its certificate.',
             'See the <a href="/en/privacy/">privacy policy</a> for local files, optional screenshots and the services involved.'),
        ]
    return [
        ('status', 'Windows 发布状态',
         f'<a href="{REPO}/releases/tag/v0.3.1">v0.3.1</a> 的 Windows 程序和 PowerShell 安装脚本均未签名。npm 和 PyPI 内置同一个 Windows 程序。Cargo 在本机从源码编译。',
         f'项目正在申请 SignPath Foundation 的免费开源签名，目前还没有发布签名版本。进度见 <a href="{REPO}/issues/3">Issue #3</a>。请保持 Windows 智能应用控制和其他安全防护开启。',
         '拟申请的签名只覆盖 Windows。macOS v0.3.1 程序使用临时签名，无法通过 Developer ID 验证发布者身份。'),
        ('verify', '运行前如何检查',
         '先把压缩包的 SHA-256 摘要和同一版本的 <code>SHA256SUMS</code> 对照。校验通过只能说明文件内容符合发布时的记录。要检查发布者，请在 Windows 解压目录中打开 PowerShell 并运行以下命令。它们不会启动待检查的文件。',
         checks,
         'v0.3.1 的预期结果是 <code>NotSigned</code>。今后检查已签名版本时，请确认状态为 <code>Valid</code>，检查时间戳，并对照发布说明核实签名证书的主体。缺少预期签名、签名无效或主体不符时请停止。'),
        ('process', '谁负责签名审批',
         '<a href="https://github.com/Wangnov">Wangnov</a> 负责代码提交和外部贡献审查，并拟担任签名请求审批人。拟采用的流程要求构建可追溯至 GitHub Actions，项目成员的 GitHub 和 SignPath 账号都要启用多因素认证，每次签名申请均由维护者人工批准。',
         f'申请获批后，适用版本将注明免费签名服务由 {credit[0]} 提供，证书由 {credit[1]} 提供，签名证书的发布者为该基金会。',
         '本地文件、可选截图和相关服务的说明见<a href="/privacy/">隐私政策</a>。'),
    ]


def generate_policies(root: Path):
    for slug, sections in [('privacy', privacy), ('signing', signing)]:
        for lang, home in PAGES.items():
            en = lang == 'en'
            other = 'zh-CN' if en else 'en'
            title = TITLES[slug][lang]
            url = home + slug + '/'
            base = '/' + home.removeprefix(SITE)
            translated = '/' + PAGES[other].removeprefix(SITE)
            entries = sections(en)
            body = []
            toc = []
            for anchor, heading, *parts in entries:
                toc.append(f'<a href="#{anchor}">{escape(heading)}</a>')
                text = ''.join(p if p.startswith('<pre>') else f'<p>{p}</p>' for p in parts)
                body.append(f'<section id="{anchor}"><h2>{escape(heading)}</h2>{text}</section>')
            alternates = ''.join(
                f'<link rel="alternate" hreflang="{key}" href="{base}{slug}/">'
                for key, base in {**PAGES, 'x-default': PAGES['en']}.items())
            html = f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Skydive CLI</title>
<link rel="canonical" href="{url}">{alternates}
<link rel="icon" href="/assets/parachute-fill.svg"><link rel="stylesheet" href="/main.css"><link rel="stylesheet" href="/policies.css">
</head><body class="document">
<header><a class="brand" href="{base}"><img class="icon" alt="" src="/assets/parachute-fill.svg">Skydive CLI</a>
<div class="right"><a hreflang="{other}" href="{translated}{slug}/"><img class="icon" alt="" src="/assets/globe-simple.svg">{"中文" if en else "EN"}</a></div></header>
<main class="wrap"><div class="mast"><h1>{title}</h1><p>{"Updated" if en else "更新于"} <time datetime="{DATE}">{DATE}</time></p></div>
<div class="reading"><aside aria-label="{"Contents" if en else "页内目录"}">{''.join(toc)}</aside>
<article>{''.join(body)}</article></div></main>
<footer class="wrap"><a href="{base}">Skydive CLI</a><a href="{base}privacy/">{TITLES["privacy"][lang]}</a><a href="{base}signing/">{TITLES["signing"][lang]}</a><a href="{REPO}">GitHub</a></footer>
</body></html>'''
            dest = root / url.removeprefix(SITE)
            dest.mkdir(exist_ok=True, parents=True)
            (dest / 'index.html').write_text(html, encoding='utf-8')
