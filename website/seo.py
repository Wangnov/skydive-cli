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
    title = ('Skydive CLI | OpenAI Skydive for macOS agents' if en
             else 'Skydive CLI | 让任意 Agent 调用 Mac 上的 OpenAI Skydive')
    desc = ('Use OpenAI Skydive from any agent with shell access to your Mac. Install the unofficial CLI, '
            'run desktop tasks and verify window snapshots. Optional agent skill.' if en else
            '用一句提示词安装 Skydive CLI。任何能在 Mac 上运行命令的 Agent 都能调用 OpenAI Skydive，派发桌面任务、查询状态、获取窗口截图。独立开源工具，附通用 Skill 和分步演示。')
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
         'url': SITE, 'description': desc, 'operatingSystem': 'macOS',
         'applicationCategory': 'DeveloperApplication', 'applicationSubCategory': 'Command-line utility',
         'softwareRequirements': 'OpenAI Skydive in ChatGPT for Mac, Xcode Command Line Tools',
         'installUrl': url + '#install', 'license': license_url, 'isAccessibleForFree': True,
         'screenshot': SITE + 'assets/step1.webp', 'sameAs': [REPO, *PACKAGES.values()],
         'author': {'@type': 'Person', 'name': 'Wangnov', 'url': 'https://github.com/Wangnov'}},
        {'@type': 'SoftwareSourceCode', '@id': source, 'name': 'Wangnov/skydive-cli',
         'codeRepository': REPO, 'programmingLanguage': 'Swift',
         'license': license_url, 'targetProduct': {'@id': app}},
    ]
    schema = json.dumps({'@context': 'https://schema.org', '@graph': graph},
                        ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    tags.append(f'<script type="application/ld+json">{schema}</script>')
    return '\n'.join(tags)


def generate(root: Path) -> None:
    links = '\n'.join(f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{url}"/>'
                      for lang, url in ALTERNATES.items())
    entries = '\n'.join(f'  <url>\n    <loc>{url}</loc>\n{links}\n  </url>' for url in PAGES.values())
    (root / 'sitemap.xml').write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
{entries}
</urlset>
''')
    (root / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
    (root / 'llms.txt').write_text(f'''# Skydive CLI

> Wangnov/skydive-cli is an independent MIT-licensed command-line tool and optional agent skill for OpenAI Skydive on macOS. Any agent with shell access to the Mac can use the CLI. Agents with image input can review window snapshots.

Skydive CLI 让 Agent 通过 Mac 上的官方 Skydive 客户端执行桌面任务。安装提示词为“为我安装 Wangnov/skydive-cli”。本项目由社区独立开发，与 OpenAI 无隶属关系。

## Start here

- [English site]({PAGES["en"]}): Demo, installation, commands and privacy.
- [中文官网]({SITE}): 中文示例、安装、命令和权限说明。
- [Agent installation guide]({RAW}INSTALL.md): Install Wangnov/skydive-cli for me.
- [Optional skill]({RAW}skills/skydive/SKILL.md): Task execution and verification.
- [English README]({RAW}README.md): Command syntax and troubleshooting.
- [中文 README]({RAW}README.zh-CN.md): 命令详解及使用边界。

## Choose one installation channel

- [Homebrew]({PACKAGES["Homebrew"]}): `brew install wangnov/tap/skydive-cli`
- [npm]({PACKAGES["npm"]}): `npm install -g skydive-skill`. The npm package named skydive-cli belongs to a different project.
- [PyPI]({PACKAGES["PyPI"]}): `uv tool install skydive-cli`
- [Cargo]({PACKAGES["Cargo"]}): `cargo install skydive-cli --locked`

## Operation

- [Commands]({PAGES["en"]}#commands): Check `skydive --version` and `skydive status`. Use one short task at a time. The JSON state frame_ready confirms capture only. Inspect the image at path before continuing.
- [Privacy and permissions]({PAGES["en"]}#faq): Requires a signed-in, unlocked Mac with Skydive open, Xcode Command Line Tools, Accessibility and Screen Recording. The bundle ID limits the captured window only. Skydive can operate the entire desktop. Never assume timeout cancelled a task.

## Source and support

- [Repository]({REPO}): Source code and license.
- [Releases]({REPO}/releases): Published versions.
- [Issues]({REPO}/issues): Remove private screenshots, paths and task details before reporting.
''')
