# 网站模板项目

基于 FastAPI + Jinja2 + 原生 HTML/CSS/JS 的可配置网站模板。页面、卡片、首页栏目和设置项全部由 `config/` 下的模块描述，配合 `kit.py` 入口即可配置后自动生成代码，无需手写页面模板和路由。

## 快速开始

```powershell
python -m pip install -r requirements.txt
python main.py
```

打开 <http://127.0.0.1:8000>。

## 目录结构

```text
.
├─ main.py                 # FastAPI 入口，自动注册配置页面
├─ site_config.py          # 统一配置加载/上下文模块
├─ kit.py                  # 模块生成入口（卡片/页面/栏目/设置项）
├─ kit.example.json        # kit 配置清单示例
├─ config/
│  ├─ site.json            # 站点品牌、标题、页脚等基础信息
│  ├─ cards.json           # 卡片模块
│  ├─ pages.json           # 页面模块（路由 / 模板 / 导航）
│  ├─ home_sections/       # 主页面栏目模块（按文件名前缀排序）
│  └─ settings/            # 设置面板分组/项目模块（按文件名前缀排序）
├─ templates/index.html    # 页面模板（配置驱动渲染）
└─ static/css, static/js   # 样式与前端脚本
```

## 配置化开发

所有内容通过统一模块配置管理，新增内容推荐使用 `kit.py`：

```powershell
python kit.py list
python kit.py add-card --name "示例卡片" --description "示例描述" --url "/demo"
python kit.py add-page --title "示例页面" --route "/demo"
python kit.py add-card-page --name "示例卡片页面" --title "示例页面" --route "/demo"
python kit.py add-section --title "示例栏目" --label "示例栏目" --content "示例栏目文本"
python kit.py add-setting --group custom --label "示例开关" --type toggle
python kit.py apply kit.example.json
```

`add-page` / `add-card-page` 会自动生成对应模板文件并写入页面配置；应用启动时会根据配置自动注册路由。新增栏目会自动出现在首页导航和内容区；新增设置项会自动出现在设置面板。详细字段说明与效果约定见 [TECH_STACK.md](./TECH_STACK.md)。

## 说明

- 本模板项目不包含背景图片与站点自定义内容，仅提供示例文案与示例卡片。
- 生成新内容后重启服务即可生效（页面搜索/路由注册在启动时完成）。
