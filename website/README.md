# Skydive CLI 官网

中文首页 https://skydivecli.com/ ，英文版 https://skydivecli.com/en/ 。

编辑 build.py 中的页面内容后运行 `python3 build.py` 重新生成两种语言的静态页面。用 `python3 -m http.server 8743 --directory static --bind 127.0.0.1` 本地预览。样式与交互分别位于 static/main.css 和 static/main.js。Cloudflare Workers 仅发布 static 目录，worker.js 负责 www 域名跳转。部署前请替换 wrangler.jsonc 中的域名和服务名。

首页使用 AI 生成的跳伞主图。两个示例均为实际运行所得的 macOS 计算器窗口截图。字体使用 Geist，图标使用 Phosphor，授权文件随资源一起提供。页面不加载第三方统计脚本。

搜索、分享与 Agent 检索元数据由 seo.py 生成。修改文案和链接后运行 `python3 -B build.py` 及 `python3 -B check.py`，核对两种语言的安装提示词、包名、结构化数据和站点地图。

隐私政策和代码签名政策由 policies.py 同步生成中英文静态页。英文隐私政策的固定地址 https://skydivecli.com/en/privacy/ 用于 WinGet 清单。版本升级时核对两端实际签名及发布者后，再更新签名状态。未获批时不要宣称已签名。
