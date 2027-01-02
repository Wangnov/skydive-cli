"""Shared metadata for the static pages, search engines and agent readers."""
import json
from html import escape
from pathlib import Path

SITE = 'https://skydivecli.com/'
REPO = 'https://github.com/Wangnov/skydive-cli'
RAW = 'https://raw.githubusercontent.com/Wangnov/skydive-cli/main/'
PAGES = {'zh-CN': SITE, 'en': SITE + 'en/'}
ALTERNATES = {**PAGES, 'x-default': PAGES['en']}
PACKAGES = {
    'npm': 'https://www.npmjs.com/package/skydive-skill',
    'PyPI': 'https://pypi.org/project/skydive-cli/',
    'Cargo': 'https://crates.io/crates/skydive-cli',
    'Homebrew': 'https://github.com/Wangnov/homebrew-tap/blob/main/Formula/skydive-cli.rb',
}


def head(en: bool) -> str:
    lang = 'en' if en else 'zh-CN'
    url = PAGES[lang]
    title = ('Skydive CLI | OpenAI Skydive on Mac and Windows' if en
             else 'Skydive CLI | 在 Mac 和 Windows 上调用 OpenAI Skydive')
    desc = ('Ask your agent to install Skydive CLI on macOS or Windows x64. Retrieve matched JSON replies directly from the local task database.' if en else
            '一句话让 Agent 在 macOS 或 Windows x64 安装并调用 Skydive CLI，派发桌面任务，从本地任务数据库读取匹配的 JSON 回复。')
    social = SITE + 'assets/social' + ('-en' if en else '') + '.png'
    alt = ('Skydive CLI. You direct your agent. It directs Skydive.' if en
           else 'Skydive CLI。你指挥 Agent，它指挥 Skydive。')
    tags = [f'<title>{escape(title)}</title>',
            f'<meta name="description" content="{escape(desc)}">',
            '<meta name="robots" content="index,follow,max-image-preview:large">',
            f'<link rel="canonical" href="{url}">',
            '<link rel="alternate" type="text/plain" href="/llms.txt" title="Skydive CLI agent guide">']
    tags.extend(f'<link rel="alternate" hreflang="{key}" href="{value}">'
                for key, value in ALTERNATES.items())
    data = {
        'og:type': 'website', 'og:site_name': 'Skydive CLI', 'og:url': url,
        'og:title': title, 'og:description': desc,
        'og:locale': 'en_US' if en else 'zh_CN',
        'og:locale:alternate': 'zh_CN' if en else 'en_US',
        'og:image': social, 'og:image:type': 'image/png',
        'og:image:width': '1200', 'og:image:height': '630', 'og:image:alt': alt,
        'twitter:card': 'summary_large_image', 'twitter:title': title,
        'twitter:description': desc, 'twitter:image': social, 'twitter:image:alt': alt,
    }
    for key, value in data.items():
        attr = 'property' if key.startswith('og:') else 'name'
        tags.append(f'<meta {attr}="{key}" content="{escape(value)}">')
    app = SITE + '#software'
    source = SITE + '#source'
    license_url = REPO + '/blob/main/LICENSE'
    graph = [
        {'@type': 'WebSite', '@id': SITE + '#website', 'name': 'Skydive CLI',
         'url': SITE, 'inLanguage': list(PAGES)},
        {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title,
         'description': desc, 'inLanguage': lang, 'image': social,
         'isPartOf': {'@id': SITE + '#website'}, 'mainEntity': {'@id': app}},
        {'@type': 'SoftwareApplication', '@id': app, 'name': 'Skydive CLI',
         'url': SITE, 'description': desc, 'operatingSystem': ['macOS', 'Windows x64'],
         'applicationCategory': 'DeveloperApplication', 'applicationSubCategory': 'Command-line utility',
         'softwareVersion': '0.3.1', 'softwareRequirements': 'Skydive in ChatGPT for Mac or Windows',
         'installUrl': url + '#install', 'license': license_url, 'isAccessibleForFree': True,
         'screenshot': SITE + 'assets/step1.webp', 'sameAs': [REPO, *PACKAGES.values()],
         'author': {'@type': 'Person', 'name': 'Wangnov', 'url': 'https://github.com/Wangnov'}},
        {'@type': 'SoftwareSourceCode', '@id': source, 'name': 'Wangnov/skydive-cli',
         'codeRepository': REPO, 'programmingLanguage': ['Swift', 'C#'],
         'license': license_url, 'targetProduct': {'@id': app}},
    ]
    schema = json.dumps({'@context': 'https://schema.org', '@graph': graph},
                        ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    tags.append(f'<script type="application/ld+json">{schema}</script>')
    return '\n'.join(tags)


def generate(root: Path) -> None:
    rows = []
    for path in ('', 'privacy/', 'signing/'):
        links = '\n'.join(f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{url}{path}"/>'
                          for lang, url in ALTERNATES.items())
        rows.extend(f'  <url>\n    <loc>{url}{path}</loc>\n{links}\n  </url>' for url in PAGES.values())
    entries = '\n'.join(rows)
    (root / 'sitemap.xml').write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
{entries}
</urlset>
''')
    (root / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
    (root / 'llms.txt').write_text(f'''# Skydive CLI

> An independent MIT-licensed CLI for OpenAI Skydive on macOS and Windows x64. Submit desktop tasks and retrieve matched JSON replies from the local task database.

Skydive CLI 支持 Mac 和 Windows，可只读查询匹配的任务回复。安装提示词为“为我安装 Wangnov/skydive-cli”。本项目与 OpenAI 无隶属关系。

## Start here

- [English site]({PAGES["en"]}): Demo, installation, commands and privacy.
- [中文官网]({SITE}): 中文示例、安装、命令和权限说明。
- [Agent installation guide]({RAW}INSTALL.md): Install Wangnov/skydive-cli for me.
- [Optional skill]({RAW}skills/skydive/SKILL.md): Task execution and verification.
- [English README]({RAW}README.md): Command syntax and troubleshooting.
- [中文 README]({RAW}README.zh-CN.md): 命令详解及使用边界。

## Install v0.3.1

- [macOS universal and Windows x64 archives]({REPO}/releases/tag/v0.3.1)
- Read [INSTALL.md]({RAW}INSTALL.md) first. Install the CLI and matching skill for the current host. Prefer a verified release archive. npm and PyPI include native programs for both systems. Cargo requires a native build toolchain. Homebrew is for Mac only.

- [Homebrew]({PACKAGES["Homebrew"]}): `brew install wangnov/tap/skydive-cli`
- [npm]({PACKAGES["npm"]}): `npm install -g skydive-skill`. The npm package named skydive-cli belongs to a different project.
- [PyPI]({PACKAGES["PyPI"]}): `uv tool install --refresh skydive-cli==0.3.1`
- [Cargo]({PACKAGES["Cargo"]}): `cargo install skydive-cli --locked`

## Operation

- On Windows, check `store` and `uia` independently. If `result_store=true` but controls are unavailable, use `prepare` and manual submission. For a paused task keep the ID and resume with `wait` after the user checks Skydive. Never submit twice.

- On macOS, `skydive frame com.apple.calculator 'Calculate 246 + 137'` submits a new task and returns a local window PNG path on frame_ready. Only capture the main display with explicit permission. Text commands never capture. Multiple Mac profiles require a single identifiable open task database.

- [Commands]({PAGES["en"]}#commands). Check `skydive --version` and `skydive status`. Use `run` or `send` when ready. Use `prepare` for manual submission. Retrieve replies with `wait ID` or `result ID`. Only state=result means a matched answer. Verify important outputs independently.
- [Permissions]({PAGES["en"]}#faq). Skydive sees and operates the desktop. Automated submission requires Accessibility on Mac and can require an elevated Windows terminal. Read-only retrieval needs the local task database. Never assume timeout cancelled a task.

## Source and support

- [Privacy policy]({PAGES["en"]}privacy/) · [隐私政策]({SITE}privacy/)
- [Code signing policy]({PAGES["en"]}signing/) · [代码签名政策]({SITE}signing/). Windows v0.3.1 is unsigned. Keep Smart App Control enabled. If blocked, stop and report the restriction.

- [Repository]({REPO}): Source code and license.
- [Releases]({REPO}/releases): Published versions.
- [Issues]({REPO}/issues): Remove private paths and task details before reporting.
''')
