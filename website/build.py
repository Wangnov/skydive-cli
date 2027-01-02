"""Generate both language editions with no client-side translation step."""
from pathlib import Path
from html import escape
from seo import head, generate
from policies import generate_policies
root = Path(__file__).parent/'static'
git = 'https://github.com/Wangnov/skydive-cli'
def icon(name):
    return f'<img class="icon" alt="" src="/assets/{name}.svg">'
def page(en):
    def t(zh,eng):return eng if en else zh
    lang=t('zh-CN','en')
    home=t('/','/en/')
    lead=t('一句话，让 Agent','Any agent. One prompt.')
    second=t('调用 Skydive。','Skydive.')
    prompt=t('为我安装 Wangnov/skydive-cli','Install Wangnov/skydive-cli for me')
    hint=t('复制这句话，发给你的 Agent','Copy this prompt and send it to your agent')
    readme=git+t('/blob/main/README.zh-CN.md','#readme')
    nav=''.join(f'<a href="#{id}">{text}</a>' for id,text in [('demo',t('演示','Demo')),('install',t('安装','Install')),('commands',t('命令','Commands')),('faq',t('常见问题','FAQ'))])
    def ask():
        return f'<button class="copy primary" aria-label="{hint} · {prompt}"><span>{prompt}</span>{icon("copy")}</button>'
    def copy(cmd):
        return f'<button class="copy" aria-label="{t("复制命令","Copy command")} {escape(cmd)}"><code>{escape(cmd)}</code>{icon("copy")}</button>'
    def selector(key,items):
        return f'<div class="switch" data-key="{key}">'+''.join(f'<button aria-pressed="{str(i==0).lower()}" data-cmd="{escape(cmd)}">{label}</button>' for i,(label,cmd) in enumerate(items))+'</div>'+copy(items[0][1])
    methods=[('npm','npm install -g skydive-skill'),('Homebrew','brew install wangnov/tap/skydive-cli'),('PyPI','uv tool install --refresh skydive-cli==0.3.1'),('Cargo','cargo install skydive-cli --locked')]
    hosts=[('Codex','codex'),('Antigravity','antigravity'),('Claude Code','claude'),('Antigravity CLI','agy'),(t('其他','Other'),'other')]
    def skillcmd(agent):return "" if agent=="other" else 'bash install.sh '+agent+' --skill-only'
    steps=[
        (t('在计算器里算 246 加 137','Calculate 246 plus 137'),
         t('打开计算器计算 246 加 137，只返回数字','Open Calculator, add 246 and 137 and return only the number'),
         t('核对任务库返回的 text 字段。第一步的预期结果为 383。','Check the text field of the matched reply. Expect 383 before continuing.'),'246 + 137 = 383'),
        (t('用当前结果乘以 7','Multiply the current result by 7'),
         t('用当前结果乘以 7，只返回数字','Multiply the current result by 7 and return only the number'),
         t('下一个任务只使用当前结果。独立计算 383 × 7，核对返回值 2681。','The next task uses the current result. Check the returned value against 383 × 7 = 2681.'),'383 × 7 = 2,681')]
    stephtml=''.join(f'''<article class="step" {"" if i==1 else "hidden"}><div class="example"><div class="count">0{i} <span>/ 02</span></div><h3>{title}</h3>{copy("skydive run '"+task+"'")}<p>{note}</p><button class="next">{t("下一步","Next step") if i==1 else t("回到第一步","Back to step one")}{icon("arrow-right" if i==1 else "arrow-left")}</button></div><figure><img loading="lazy" src="/assets/step{i}.webp" width="460" height="816" alt="{alt}"></figure></article>''' for i,(title,task,note,alt) in enumerate(steps,1))
    task=t("任务","task")
    commands=[
        ('status',t('分别检查自动派发和任务库读取权限。','Check automatic submission and local database access separately.')),
        ("run '"+task+"'",t('提交一次，等待读取已完成的任务标题。','Submit once and wait for a completed task title.')),
        ("run --url '"+task+"'",t('检查 HTTP(S) 地址格式，按原样返回链接。','Check HTTP(S) syntax and preserve the returned address.')),
        ("prepare '"+task+"'",t('生成带标记的完整请求，由用户自行提交。','Generate the exact request for manual submission.')),
        ("send '"+task+"'",t('提交后短暂等待编号或结果。','Submit a task and get an ID or an immediate reply.')),
        ('wait ID',t('等待同一编号的匹配记录。','Wait for a matching task record.')),
        ("frame com.apple.calculator '"+task+"'",t('仅 Mac。派发新任务，完成后截取计算器窗口，返回本机 PNG 路径。可能需要录屏权限。','Mac only. Submit a new task and save the Calculator window as a local PNG on completion. May require Screen Recording permission.')),
        ('result ID',t('立即查询该任务的当前状态或回复。','Check the recorded reply or state immediately.'))]
    faq=[
        (t('Windows 上能读任务库，为什么不能派发？','Why can Windows read replies but not submit tasks?'),
         t('运行 skydive status，分别查看 store 和 uia。多个库中只能有一个由当前 Skydive 持有。如果只看到输入容器，请用 prepare 手动提交一次，再用 wait 查询。','Check store and uia in skydive status. Multiple profiles require one database held by the current Skydive process. If only the input container is visible, use prepare, submit manually once and retrieve the reply with wait.')),
        (t('支持哪些系统？','Which systems are supported?'),t('支持 macOS 14 及以上的 Apple Silicon 和 Intel 机型，以及 Windows 10 22H2 及以上的 x64 电脑。暂不支持 Linux、WSL 和 Windows ARM。','Use macOS 14+ on Apple Silicon or Intel, or Windows 10 22H2+ on x64. Linux, WSL and Windows ARM are unsupported.')),
        (t('我的 Agent 能用吗？','Will it work with my agent?'),
         t('能在 Mac 或 Windows x64 电脑上执行命令的 Agent 可以使用 CLI。可按需安装 Skill。','Any agent with shell access to a Mac or x64 Windows PC can use the CLI. The skill is optional.')),
        (t('这是官方工具吗？','Is this an official OpenAI tool?'),
         t('这是独立的 MIT 开源项目，与 OpenAI 无隶属关系。它通过客户端提交任务，不读取登录令牌。','This independent MIT project is unaffiliated with OpenAI. It submits tasks through the desktop app without reading login tokens.')),
        (t('回复是如何返回的？','How do replies reach the CLI?'),
         t('CLI 只读打开本地 SQLite 任务库，核对新请求、任务编号、提交编号和随机尾标。客户端更新可能改变数据库结构。','The CLI opens the local SQLite task database read-only. It matches the request, task ID, submission ID and end marker. App updates can change this format.')),
        (t('如何判断任务成功？','How do I verify a task?'),
         t('只有 state=result 表示回复匹配成功。模型仍可能写错，重要结果请与实际文件或业务记录核对。','Look for state=result. This matches a reply to your task. Verify important outcomes against the original file or service.')),
        (t('任务超时了怎么办？','What happens on timeout?'),
         t('约 90 秒后 CLI 停止等待。用 result 查询原编号，避免重复派发。如需取消，请在客户端选择 Stop Skydive。','After about 90 seconds the CLI stops waiting. Use result with the same ID before retrying. To cancel, choose Stop Skydive in the client.'))]
    brand=f'<a class="brand" href="{home}">{icon("parachute-fill")}Skydive CLI</a>'
    html=f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{head(en)}
<link rel="icon" href="/assets/parachute-fill.svg"><link rel="preload" href="/assets/geist.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/main.css"><script defer src="/main.js"></script></head>
<body><main>
<section class="hero"><img class="sky" src="/assets/sky.webp" alt="" fetchpriority="high">
<header>{brand}<nav id="nav">{nav}</nav><div class="right"><a href="{t('/en/','/')}" class="lang">{icon('globe-simple')}{t('EN','中文')}</a><a class="github" href="{git}">{icon('github-logo-fill')}GitHub</a><button class="menu" aria-label="{t('导航','Menu')}" aria-controls="nav" aria-expanded="false">{icon('list')}</button></div></header>
<div class="lead wrap"><h1><span>{lead}</span><span>{second}</span></h1>
<p>{t('在 Mac 或 Windows 上派发桌面任务，<br class="desktop">从本地任务库获取 JSON 回复。','Run desktop tasks on Mac or Windows and get JSON replies from the local task database.')}</p>
<div class="actions"><div class="ask"><small>{hint}</small>{ask()}</div><a href="#demo">{icon("play-fill")}{t("查看演示","See it in action")}</a></div></div>
<a class="down" href="#demo" aria-label="{t('向下滚动','Scroll down')}">{icon('arrow-down')}</a>
</section>
<section class="wrap block" id="demo"><div class="sectionhead"><h2>{t('核对结果，再继续','Check the reply before continuing')}</h2><span>{t('两步示例 · macOS 计算器','Two steps in macOS Calculator')}</span></div>
<div class="replay" aria-live="polite">{stephtml}</div></section>
<section class="wrap block split" id="install"><div><h2>{t('开始使用','Get started')}</h2><p>{t('在 ChatGPT 中打开 Skydive 并完成设置。它能看到和操作桌面。自动派发需要 Mac 辅助功能权限，部分 Windows 电脑需要管理员终端。','Open Skydive in ChatGPT and complete setup. Skydive can see and control the desktop. Submission uses Mac Accessibility and may require an elevated Windows terminal.')}</p>
<a class="out" id="download" href="{git}/releases/tag/v0.3.1">{t('下载 Mac 或 Windows 版','Download for Mac or Windows')}{icon('arrow-up-right')}</a>
<p><a href="{git}/releases/tag/v0.3.1">{t('所有平台和 SHA256SUMS','All platforms and SHA256SUMS')}</a></p>
<p>{t('没有自动派发权限时，可以用 prepare 手动提交。','Use prepare for manual submission when needed.')}</p>
<p class="release-note">{t('Windows 版 0.3.1 尚未签名。请保持系统安全防护开启。','Windows v0.3.1 is unsigned. Keep system protections enabled.')} <a href="{home}signing/">{t('代码签名政策','Code signing policy')}</a></p></div>
<div class="setup"><h3>{t('让 Agent 安装','Ask your agent to install it')}</h3>
<p>{hint}</p>{ask()}
<p>{t('Agent 会识别平台，安装 CLI 和对应 Skill，检查版本与状态。系统授权由你完成。','Your agent selects the platform, installs the CLI and matching skill, then checks version and status. Review system permissions yourself.')}</p>
<a class="out" href="{git}/blob/main/INSTALL.md">{t('查看安装指南','Read the installation guide')}{icon('arrow-up-right')}</a>
<details class="manual"><summary>{t('手动安装','Install manually')}{icon('plus')}</summary><div>
<h3>{t('包管理器','Package managers')}</h3><p>{t("npm 与 PyPI 自带原生程序，Cargo 需要构建工具，Homebrew 仅限 Mac。","npm and PyPI include native binaries. Cargo needs build tools. Homebrew is Mac only.")}</p>{selector("cli",methods)}
<h3>{t('选装 Skill','Add the optional skill')}</h3>{selector("skill",[(name,skillcmd(a)) for name,a in hosts])}
<p id="skillnote">{t('在解压后的 Mac 发布包目录中执行。将保留自定义 Skill。','Run inside the extracted Mac release. Custom skills are preserved.')}</p>
<a class="out" href="{git}/tree/main/skills/skydive">{t('查看 Skill 源文件','View the skill file')}{icon('arrow-up-right')}</a></div></details></div></section>
<section class="wrap block split" id="commands"><div><h2>{t('命令速查','Commands')}</h2><p>{t('标准输出为 JSON。一次派发一个任务，先核对结果，再继续执行。','All commands return JSON. Submit one task at a time and verify each result.')}</p><a class="out" href="{readme}">README {icon("arrow-up-right")}</a></div><div class="rows">{''.join(f'<div><code>skydive {cmd}</code><p>{note}</p></div>' for cmd,note in commands)}</div></section>
<section class="wrap block split" id="faq"><h2>{t('常见问题','FAQ')}</h2><div>{''.join(f'<details><summary>{q}{icon("plus")}</summary><p>{a}</p></details>' for q,a in faq)}</div></section>
</main><footer class="wrap">{brand}<span>{t('独立开源项目，与 OpenAI 无隶属关系。','An independent project, unaffiliated with OpenAI.')}</span><a href="{home}privacy/">{t('隐私政策','Privacy policy')}</a><a href="{home}signing/">{t('代码签名政策','Code signing policy')}</a><a href="{git}/blob/main/LICENSE">MIT</a><a href="{git}/issues">{t('反馈','Issues')}</a></footer>
<div class="toast" role="status" hidden></div></body></html>'''
    path=root/('en' if en else '')
    path.mkdir(exist_ok=True)
    (path/'index.html').write_text(html)
for en in (True,False):page(en)

generate(root)
generate_policies(root)
