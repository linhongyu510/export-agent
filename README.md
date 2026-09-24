# export-agent

**微信公众平台 Markdown 草稿上传工具** — 把一篇带 YAML Front Matter 的 Markdown
文章，转换成公众号排版的 HTML，自动上传其中的图片，并作为草稿推送到微信公众平台的草稿箱。

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 它做什么

给定一个 Markdown 文件，`export-agent` 会依次：

1. **解析 Front Matter**：读取 `title` / `author` / `digest` / `cover_image`；缺项时
   自动从正文回退推断（首个标题作标题、首个引用或段落作摘要、首张图片作封面）。
2. **内联 base64 图片**：把正文里 `data:image/...;base64,...` 的内嵌图片落盘到
   `images/` 并改写为本地引用。
3. **换取 access_token**：调用微信 `cgi-bin/token`，并把 token 缓存到
   `.token_cache.json`，未过期时复用。
4. **上传图片**：封面图走 `material/add_material`（永久素材，返回 `media_id`），
   正文图片走 `media/uploadimg`（返回 CDN URL），并回填到 HTML。
5. **Markdown → 公众号 HTML**：用 `markdown` 渲染后，用 BeautifulSoup 给每个元素
   **注入内联样式**（公众号不支持外部 CSS）。
6. **推送草稿**：调用 `draft/add` 写入草稿箱，返回草稿 `media_id`。

> 它只写入**草稿箱**，不会自动群发/发布 —— 最终发布仍由你在公众号后台确认。

## 安装

需要 **Python 3.9+**。

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 配置

在项目根目录创建 `.env`（可从 `env.example` 复制），填入公众号后台的凭据：

```dotenv
APP_ID=your_app_id_here
APP_SECRET=your_app_secret_here
PUBLIC_ACCOUNT_NAME=你的公众号名称   # 可选，作为文章作者名
```

`.env` 与 `.token_cache.json` 都已在 `.gitignore` 中，不会被提交。**切勿把真实的
AppID / AppSecret 写进仓库。** 另外，微信要求调用方 IP 在公众号后台的 **IP 白名单**内。

## 使用

```bash
python main.py path/to/article.md          # 上传为草稿
python main.py path/to/article.md -v       # 打印详细日志
```

文章顶部的 Front Matter 形如（见 [`example_article.md`](./example_article.md)）：

```markdown
---
title: "我的文章标题"
author: "作者名"
digest: "一句话摘要（超过 20 字会被截断）"
cover_image: "./images/cover.jpg"
---

# 正文标题

正文内容……
```

`title` / `author` / `digest` 为必填；缺失时工具会尝试从正文推断，仍拿不到则报错退出。

## 模块结构

```
main.py           # CLI 入口：串起校验→读取→取 token→传图→转 HTML→发草稿
config.py         # 从 .env 读取配置、拼装各 API URL
auth.py           # access_token 获取与本地缓存（load/save/is_valid/fetch/get）
utils.py          # Front Matter 解析、base64 图片抽取、正文默认值推断
image_handler.py  # 封面/正文图片上传与 URL 回填
converter.py      # Markdown→HTML + 内联样式注入
publisher.py      # 调用 draft/add 写入草稿箱
```

## 测试

纯逻辑（Front Matter 解析、默认值推断、base64 抽取、HTML 转换）可完全离线测试，
无需任何凭据：

```bash
pip install pytest
python -m pytest tests/ -q
```

## License

[MIT](./LICENSE)
