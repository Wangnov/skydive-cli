"""Generate both language editions with no client-side translation step."""
from pathlib import Path
from html import escape
from seo import head, generate
root = Path(__file__).parent/'static'
git = 'https://github.com/Wangnov/skydive-cli'
def icon(name):
    return f'<img class="icon" alt="" src="/assets/{name}.svg">'
def page(en):
    def t(zh,eng):return eng if en else zh
    lang=t('zh-CN','en')
    home=t('/','/en/')
    lead=t('你指挥 Agent，','You direct your agent.')
    second=t('它指挥 Skydive。','It directs Skydive.')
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
    methods=[('Homebrew','brew install wangnov/tap/skydive-cli'),('npm','npm install -g skydive-skill'),('PyPI','uv tool install skydive-cli'),('Cargo','cargo install skydive-cli --locked')]
    hosts=[('Codex','codex'),('Antigravity','antigravity'),('Claude Code','claude'),('Antigravity CLI','agy'),(t('其他','Other'),'other')]
    def skillcmd(agent):return "" if agent=="other" else 'bash "$(brew --prefix skydive-cli)/share/skydive-cli/install-skill.sh" '+agent
    steps=[(t('在计算器里算 246 加 137','Calculate 246 plus 137'),t('打开计算器，清零后计算 246 加 137，保留算式','Open Calculator, clear it, then add 246 and 137'),t('Agent 打开返回的窗口截图，确认算式和结果 383，再派下一步。','The agent opens the returned snapshot and checks the expression and result, 383, before continuing.'),'246 + 137 = 383'),(t('用当前结果乘以 7','Multiply the current result by 7'),t('用当前结果乘以 7','Multiply the current result by 7'),t('第二条指令不含起始数字。截图显示 383 × 7 = 2,681，确认两步已经衔接。','The second prompt omits the starting number. The snapshot confirms that Calculator continued from 383 to 2,681.'),'383 × 7 = 2,681')]
    stephtml=''.join(f'''<article class="step" {"" if i==1 else "hidden"}><div class="example"><div class="count">0{i} <span>/ 02</span></div><h3>{title}</h3>{copy("skydive frame com.apple.calculator '"+task+"'")}<p>{note}</p><button class="next">{t("下一步","Next step") if i==1 else t("回到第一步","Back to step one")}{icon("arrow-right" if i==1 else "arrow-left")}</button></div><figure><img loading="lazy" src="/assets/step{i}.webp" width="460" height="816" alt="{alt}"></figure></article>''' for i,(title,task,note,alt) in enumerate(steps,1))
    task=t("任务","task")
    commands=[('status',t('查看客户端状态和屏幕录制权限。','Check the app state and screen recording access.')),("frame BUNDLE_ID '"+task+"'",t('等待客户端空闲，返回目标应用的窗口截图路径。','Wait for idle and return the path to a window snapshot.')),("run '"+task+"'",t('等待并识别 Skydive 的单行文字标注。','Read a short on-screen reply with local OCR.')),("send '"+task+"'",t('异步派发文字任务，返回本地编号。','Submit a text task and get a local ID.')),("wait ID",t('等待带编号的回复，或读取缓存。','Wait for a matching reply or load a cached result.')),("result ID",t('立即查询缓存或可见标注。','Check the cache or visible annotation immediately.'))]
    faq=[(t('我的 Agent 能用吗？','Will it work with my agent?'),t('能在这台 Mac 上运行本地命令，就能调用 CLI。支持读取图片的 Agent 还能直接看图验收。Skill 只是一份使用说明，可以选装。','Any agent with shell access to your Mac can use the CLI. Agents that can open images can also verify screenshots. The skill is an optional guide.')),(t('这是 OpenAI 的官方工具吗？','Is this an official OpenAI tool?'),t('这是独立开发的 MIT 开源项目，与 OpenAI 无隶属关系。CLI 通过 macOS 辅助功能操作已登录的','This independent MIT-licensed project is unaffiliated with OpenAI. It uses macOS Accessibility to operate the signed-in ')+f'<a href="https://openai.com/index/meet-skydive/">Skydive</a>'+t(' 客户端，不读取账户令牌。',' app without reading account tokens.')),
    (t('截图会保存在哪里？','Where are snapshots stored?'),t('截图和文字结果保存在本机','Snapshots and text stay in ')+ ' <code>~/Library/Application Support/SkydiveAXCLI/</code> '+t('，直到手动删除。Bundle ID 只限定截图范围，Skydive 仍可查看并操作整个桌面。请收起敏感窗口。','until you delete them. The bundle ID limits the snapshot only. Skydive can still see and control the desktop. Hide sensitive windows first.')),
    (t('如何判断任务成功？','How do I verify a task?'),t('frame_ready 表示图片已生成。让 Agent 打开 path，核对窗口、内容和预期变化。导出文件时还要检查文件本身。文字识别可能有误。','frame_ready means a snapshot exists. Ask the agent to open path and check the app, content and expected change. For exports, verify the file too. OCR can make mistakes.')),
    (t('任务超时了怎么办？','What happens on timeout?'),t('等待约 90 秒后 CLI 会停止等待，客户端可能仍在执行。先用 skydive status 核对状态，避免重复派发。需要中止时，在官方客户端选择 Stop Skydive。','After about 90 seconds the CLI stops waiting. The app may still be working. Check skydive status before retrying. To cancel, choose Stop Skydive in the app.'))]
    brand=f'<a class="brand" href="{home}">{icon("parachute-fill")}Skydive CLI</a>'
    html=f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{head(en)}
<link rel="icon" href="/assets/parachute-fill.svg"><link rel="preload" href="/assets/geist.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/main.css"><script defer src="/main.js"></script></head>
<body><main>
<section class="hero"><img class="sky" src="/assets/sky.webp" alt="" fetchpriority="high">
<header>{brand}<nav id="nav">{nav}</nav><div class="right"><a href="{t('/en/','/')}" class="lang">{icon('globe-simple')}{t('EN','中文')}</a><a class="github" href="{git}">{icon('github-logo-fill')}GitHub</a><button class="menu" aria-label="{t('导航','Menu')}" aria-controls="nav" aria-expanded="false">{icon('list')}</button></div></header>
<div class="lead wrap"><h1><span>{lead}</span><span>{second}</span></h1>
<p>{t('任何能在 Mac 上运行命令的 Agent，<br class="desktop">都能通过 OpenAI Skydive 操作桌面、获取截图。','Any agent with shell access to your Mac can use OpenAI Skydive to run apps and capture results.')}</p>
<div class="actions"><div class="ask"><small>{hint}</small>{ask()}</div><a href="#demo">{icon("play-fill")}{t("查看演示","See it in action")}</a></div></div>
<a class="down" href="#demo" aria-label="{t('向下滚动','Scroll down')}">{icon('arrow-down')}</a>
</section>
<section class="wrap block" id="demo"><div class="sectionhead"><h2>{t('看图，再走下一步','See the result. Then continue.')}</h2><span>{t('实测回放 · macOS 计算器','Recorded example · macOS Calculator')}</span></div>
<div class="replay" aria-live="polite">{stephtml}</div></section>
<section class="wrap block split" id="install"><div><h2>{t('开始使用','Get started')}</h2><p>{t('在已解锁的 Mac 上登录并打开官方 Skydive。安装 Xcode 命令行工具，按系统提示为终端或 Agent 宿主开启辅助功能和屏幕录制权限。','Open Skydive on an unlocked Mac and sign in. Install Xcode Command Line Tools and allow Accessibility and Screen Recording for your terminal or agent host.')}</p></div>
<div class="setup"><h3>{t('让 Agent 安装','Ask your agent to install it')}</h3>
<p>{hint}</p>{ask()}
<p>{t('Agent 可按仓库指南安装 CLI，按需添加 Skill，并检查版本和连接状态。系统授权由你完成。','Your agent can follow the repository guide, install the CLI and optional skill, then check the version and connection. Approve macOS permissions yourself.')}</p>
<a class="out" href="{git}/blob/main/INSTALL.md">{t('查看安装指南','Read the installation guide')}{icon('arrow-up-right')}</a>
<details class="manual"><summary>{t('手动安装','Install manually')}{icon('plus')}</summary><div>
<h3>{t('安装 CLI','Install the CLI')}</h3>{selector("cli",methods)}
<h3>{t('选装 Skill','Add the optional skill')}</h3>{selector("skill",[(name,skillcmd(a)) for name,a in hosts])}
<p id="skillnote">{t('以上命令适用于 Homebrew 安装。已有 Skill 不会被覆盖。','This command uses the Homebrew installation. Existing skills are preserved.')}</p>
<a class="out" href="{git}/tree/main/skills/skydive">{t('查看 Skill 源文件','View the skill file')}{icon('arrow-up-right')}</a></div></details></div></section>
<section class="wrap block split" id="commands"><div><h2>{t('命令速查','Commands')}</h2><p>{t('标准输出为 JSON。一次派发一个任务，先核对结果，再继续执行。','All commands return JSON. Submit one task at a time and verify each result.')}</p><a class="out" href="{readme}">README {icon("arrow-up-right")}</a></div><div class="rows">{''.join(f'<div><code>skydive {cmd}</code><p>{note}</p></div>' for cmd,note in commands)}</div></section>
<section class="wrap block split" id="faq"><h2>{t('常见问题','FAQ')}</h2><div>{''.join(f'<details><summary>{q}{icon("plus")}</summary><p>{a}</p></details>' for q,a in faq)}</div></section>
</main><footer class="wrap">{brand}<span>{t('独立开源项目，与 OpenAI 无隶属关系。','An independent project, unaffiliated with OpenAI.')}</span><a href="{git}/blob/main/LICENSE">MIT</a><a href="{git}/issues">{t('反馈','Issues')}</a></footer>
<div class="toast" role="status" hidden></div></body></html>'''
    path=root/('en' if en else '')
    path.mkdir(exist_ok=True)
    (path/'index.html').write_text(html)
for en in (True,False):page(en)

generate(root)
