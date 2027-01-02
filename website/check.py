"""Keep prompts, package names and search metadata in sync across both locales."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from seo import PAGES
from policies import DATE, MAC, WIN, TITLES

site = Path(__file__).parent
root = site / 'static'
sitemap = ET.parse(root / 'sitemap.xml')
assert {n.text for n in sitemap.findall('.//{*}loc')} == {
    home + path for home in PAGES.values() for path in ('', 'privacy/', 'signing/')
}
for lang, url in PAGES.items():
    en = lang == 'en'
    doc = (root / ('en/index.html' if en else 'index.html')).read_text()
    readme = (site.parent / ('README.md' if en else 'README.zh-CN.md')).read_text()
    for slug, titles in TITLES.items():
        relative = f'/{slug}/' if not en else f'/en/{slug}/'
        address = url + slug + '/'
        policy = (root / relative[1:] / 'index.html').read_text()
        assert f'href="{relative}"' in doc
        assert all(address in source for source in (readme, (site.parent / 'INSTALL.md').read_text(), (root / 'llms.txt').read_text()))
        assert policy.count('<h1>') == 1 and f'<h1>{titles[lang]}</h1>' in policy
        assert f'rel="canonical" href="{address}"' in policy and f'datetime="{DATE}"' in policy
        assert all(f'hreflang="{locale}" href="{page}{slug}/"' in policy for locale, page in PAGES.items())
        assert all(f'id="{anchor}"' in policy for anchor in re.findall(r'href="#([^"]+)"', policy))
        assert '<script' not in policy
        markers = (MAC, WIN, 'lsof', '.json', '.png', '.bin', 'frame', 'screen', 'Cloudflare', 'openai.com/policies/privacy-policy/') if slug == 'privacy' else (
            'NotSigned', '0.3.1', 'Smart App Control' if en else '智能应用控制', 'Get-AuthenticodeSignature',
            'SignPath Foundation', 'Developer ID', 'github.com/Wangnov', '/en/privacy/' if en else '/privacy/')
        assert all(marker in policy for marker in markers), (lang, slug)
    prompt = 'Install Wangnov/skydive-cli for me' if en else '为我安装 Wangnov/skydive-cli'
    assert prompt in readme and doc.count(f'<span>{prompt}</span>') == 2
    for command in ('brew install wangnov/tap/skydive-cli', 'npm install -g skydive-skill',
                    'uv tool install --refresh skydive-cli==0.3.1', 'cargo install skydive-cli --locked'):
        assert all(command in text for text in [doc, (site.parent / 'INSTALL.md').read_text(), (root / 'llms.txt').read_text()])
    for text in (doc, readme, (root / 'llms.txt').read_text()):
        assert 'Windows' in text and 'prepare' in text and 'skydive frame' in text
    assert 'skydive run' in doc and '/releases/tag/v0.3.1' in doc
    assert 'id="download"' in doc and 'SHA256SUMS' in doc
    assert '0.3.1' in readme and 'install.sh codex --skill-only' in doc
    assert doc.count('rel="canonical"') == 1 and f'rel="canonical" href="{url}"' in doc
    schema = re.search(r'<script type="application/ld\+json">(.*?)</script>', doc)
    graph = json.loads(schema[1])['@graph']
    assert any(item.get('@type') == 'WebPage' and item.get('url') == url for item in graph)
    assert any(item.get('@type') == 'SoftwareApplication' for item in graph)
    for asset in re.findall(r'(?:src|href|content)="(?:https://skydivecli.com)?/(assets/[^"]+)"', doc):
        assert (root / asset).is_file(), asset
print('OK')
