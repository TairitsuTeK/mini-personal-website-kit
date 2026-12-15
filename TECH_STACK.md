# 网站技术栈说明书

## 1. 技术栈

| 层级 | 选型 |
| --- | --- |
| 语言 | Python 3.10+（当前验证环境 Python 3.12） |
| Web 框架 | FastAPI |
| 模板引擎 | Jinja2 |
| 数据校验 | Pydantic |
| ASGI 服务器 | Uvicorn |
| 前端 | 原生 HTML / CSS / JavaScript（无构建步骤） |
| 图标 / 字体 | Font Awesome、Google Fonts |

完整站点项目在此基础上使用 `aiosqlite` / SQLite、`slowapi`、`aiofiles`、`python-multipart`、`python-dotenv` 等依赖。

## 2. 统一模块化架构

两个项目（模板项目与完整项目）使用完全相同的配置模块约定：

```text
config/
├─ site.json                # 站点基础信息（品牌、标题、页脚、默认栏目）
├─ cards.json               # 卡片列表：{"cards": [ ... ]}
├─ pages.json               # 页面列表：{"pages": [ ... ]}
├─ home_sections/           # 主页面栏目：每个 JSON 文件一个栏目，按文件名前缀排序
└─ settings/                # 设置面板分组：每个 JSON 文件一个分组，按文件名前缀排序
site_config.py              # 统一加载配置、生成页面上下文、收集栏目文本
kit.py                      # 统一生成入口（CLI + JSON 清单）
```

核心约定：

- 所有内容模块都是 JSON 数据，不直接在模板里写死。
- `site_config.py` 提供 `load_site` / `load_cards` / `load_pages` / `load_sections` / `load_settings` / `merge_context` 等统一接口；`templates` 通过 `site`、`cards`、`pages`、`home_sections`、`settings`、`frontend_config` 读取配置。
- `main.py` 的 `render_template()` 会自动合并模块配置上下文；带有 `"auto": true` 的页面配置会在应用启动时自动注册路由，无需手写路由代码。
- 主页面由 `home_sections` 自动生成导航按钮与栏目内容，`settings` 自动生成设置面板，`cards` 自动生成首页卡片。
- 前端通用的动态设置项由 `static/js/site.js` 中的通用设置引擎处理，配置后无需额外 JS。

## 3. 模块字段说明

### 3.1 site.json

```json
{
  "profile": "template",
  "brand": {"title": "示例站点", "subtitle": "Sample Site", "icon": "fa-cube"},
  "meta": {"title": "示例站点", "description": "示例描述", "theme_color": "#f4f4f9", "dark_color": "#14131f"},
  "footer": {"lines": ["© 2026 示例站点"], "version": "1.0.0"},
  "home": {"active_section": "home"}
}
```

### 3.2 cards.json

```json
{
  "cards": [
    {
      "id": 1,
      "name": "模板卡片",
      "description": "示例卡片描述文本",
      "url": "/demo",
      "image": "",
      "category": "示例分类",
      "tags": ["示例标签"],
      "icon": "🧩",
      "link_label": "访问网站",
      "info_label": "站内页面"
    }
  ]
}
```

### 3.3 pages.json

```json
{
  "pages": [
    {
      "id": "demo",
      "title": "示例页面",
      "route": "/demo",
      "template": "demo.html",
      "auto": true,
      "nav": {"label": "示例页面", "icon": "fa-file"}
    }
  ]
}
```

`auto: true` 的页面由 `main.py` 在启动时自动注册 GET 路由；模板文件由 `kit.py add-page` 自动生成。

### 3.4 home_sections/*.json

每个文件一个栏目对象：

```json
{
  "id": "demo-section",
  "nav": {"label": "示例栏目", "icon": "fa-circle-info"},
  "type": "article",
  "search": {"title": "示例栏目", "url": "/#section-demo-section", "category": "首页", "keywords": "示例 栏目"},
  "data": {
    "kicker": "Sample",
    "heading": "示例栏目",
    "blocks": [
      {"type": "paragraph", "text": "示例栏目文本"}
    ]
  }
}
```

- `type`: `landing`（首屏 + 卡片区）或 `article`（标题 + 内容块）。
- `blocks` 支持：`heading`（level/text/icon）、`paragraph`（text/html）、`list`（items 字符串或 `{text, del, html}`）、`image`（src/alt/onerror/notes）。
- 文件名前缀控制顺序（如 `00-home.json`、`10-updateinfo.json`、`20-about.json`）。

### 3.5 settings/*.json

每个文件一个设置分组：

```json
{
  "id": "theme",
  "label": "主题",
  "icon": "fa-palette",
  "open": true,
  "summary_id": "sumTheme",
  "summary_default": "默认",
  "items": [
    {
      "type": "segmented",
      "id": "themeGroup",
      "data_attr": "theme",
      "key": "theme",
      "options": [
        {"value": "auto", "label": "跟随系统"},
        {"value": "light", "label": "浅色"},
        {"value": "dark", "label": "深色"}
      ]
    }
  ]
}
```

常用 `item.type`：

- `segmented`: 分段按钮组
- `toggle`: 通用开关（配置驱动）
- `slider`: 通用滑块（配置驱动）
- `text` / `label`: 提示文字 / 小标题
- `palette_grid` / `color_accent` / `layout_preview` / `background_picker` / `switches`: 站点内置控件

## 4. 使用 kit 新增内容

`kit.py` 是统一生成入口，所有命令都只修改 `config/` 或生成模板文件，不需要手写路由代码。

### 4.1 查看当前模块

```powershell
python kit.py list
```

### 4.2 新建卡片

```powershell
python kit.py add-card --name "示例卡片" --description "示例描述" --url "/demo" --category "示例分类" --tags "示例,模板" --icon "🧩"
```

效果：追加到 `config/cards.json`，首页卡片区自动显示。

### 4.3 新建页面

```powershell
python kit.py add-page --title "示例页面" --route "/demo" --nav-label "示例页面" --nav-icon "fa-file"
```

效果：

- 自动创建模板文件 `templates/<id>.html`（完整项目使用 `extends "base.html"` 骨架，模板项目生成独立页面骨架）
- 追加 `config/pages.json` 记录，`auto: true`
- `main.py` 启动时自动注册 `/demo` 路由

### 4.4 新建卡片页面（页面 + 卡片一起）

```powershell
python kit.py add-card-page --name "示例卡片页面" --title "示例页面" --route "/demo" --description "示例描述" --category "示例分类" --tags "示例,页面"
```

效果：同时生成页面模板、页面配置和对应卡片。

### 4.5 新建主页面栏目

```powershell
python kit.py add-section --title "示例栏目" --label "示例栏目" --icon "fa-circle-info" --kicker "Sample" --content "示例栏目文本"
```

效果：在 `config/home_sections/` 生成新的栏目 JSON 文件；首页导航按钮和内容区域自动出现，支持 hash 跳转 `/#section-<id>`。

### 4.6 新建设置项目

```powershell
python kit.py add-setting --group custom --group-label "自定义设置" --label "示例开关" --id switchExample --key example --type toggle --default true --effect-class example-enabled
python kit.py add-setting --group custom --label "显示模式" --id modeGroup --key mode --type segmented --options "compact=紧凑,comfortable=舒适"
python kit.py add-setting --group custom --label "卡片宽度" --id widthSlider --key cardWidth --type slider --min 200 --max 800 --default 360 --suffix "px"
```

效果：

- 自动写入 `config/settings/<顺序>-<group>.json`
- 设置面板自动渲染对应控件
- `static/js/site.js` 通用设置引擎自动持久化（localStorage `site-module-settings`）并应用效果：
  - `toggle`: 切换 `body` 类 `setting-<key>` 或 `effect.value`
  - `segmented`: 设置 CSS 变量 `--setting-<key>`
  - `slider`: 设置 CSS 变量 `--setting-<key>`（可带单位）
- 在 `static/css/site.css` 中使用对应类或 CSS 变量即可生效，无需写 JS。

### 4.7 通过 JSON 清单批量生成

复制 `kit.example.json` 并修改配置，然后执行：

```powershell
python kit.py apply my-kit.json
```

清单格式：

```json
{
  "cards": [{"name": "示例卡片", "description": "示例描述", "url": "/demo", "tags": "示例,模板"}],
  "pages": [{"id": "demo", "title": "示例页面", "route": "/demo", "with_card": true, "name": "示例卡片页面"}],
  "sections": [{"id": "demo-section", "title": "示例栏目", "label": "示例栏目", "content": "示例栏目文本"}],
  "settings": [{"group": "custom", "id": "switchExample", "key": "example", "label": "示例开关", "type": "toggle"}]
}
```

`pages` 中带 `"with_card": true` 时会同时生成卡片（等价于 `add-card-page`）。

## 5. 开发约定

1. 新增内容后重启服务，使路由和配置上下文重新加载。
2. `id` / `route` / 模板文件名必须唯一；模板文件名默认是 `<page-id>.html`。
3. 栏目和设置分组按 `config/home_sections/`、`config/settings/` 下文件名前缀排序，前缀数字决定显示顺序。
4. 不需要手动修改 `main.py` 添加页面路由；`auto: true` 页面由配置自动注册。
5. 页面文案请尽量放在配置或模板内容块中，便于统一维护。

