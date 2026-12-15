from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import sys

import site_config as cfg


STANDALONE_PAGE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
    <title>{{ page_title }}</title>
    <meta name="description" content="{{ site.meta.description }}">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link rel="stylesheet" href="/static/css/site.css">
    <script>window.SITE_MODULES = {{ frontend_config|tojson }};</script>
</head>
<body class="layout-balanced">
    <header class="topbar">
        <a class="brand" href="/">
            <div class="brand-logo"><i class="fas {{ site.brand.icon }}"></i></div>
            <div class="brand-text">
                <span class="brand-title">{{ site.brand.title }}</span>
                <span class="brand-sub">{{ site.brand.subtitle }}</span>
            </div>
        </a>
        <nav class="nav-center"><a class="nav-pill active" href="__ROUTE__"><i class="fas __ICON__"></i><span>__LABEL__</span></a></nav>
    </header>
    <main class="page">
        <div class="subpage">
            <header class="subpage-head">
                <div class="head-text">
                    <span class="section-kicker">__PAGE_ID__</span>
                    <h1 class="subpage-title">{{ page_title }}</h1>
                    <p class="subpage-desc">示例页面说明文本，请编辑本模板填充内容。</p>
                </div>
                <div class="subpage-actions"><a class="btn btn-ghost" href="/"><i class="fas fa-house"></i><span>返回首页</span></a></div>
            </header>
            <div class="panel"><p>示例页面内容。</p></div>
        </div>
    </main>
    <script src="/static/js/site.js"></script>
</body>
</html>
'''

FULL_PAGE = '''{% extends "base.html" %}
{% block content %}
<div class="subpage">
    <header class="subpage-head">
        <div class="head-text">
            <span class="section-kicker">{{ page.nav.label|default(page_title) }}</span>
            <h1 class="subpage-title">{{ page_title }}</h1>
            <p class="subpage-desc">示例页面说明文本，请编辑本模板填充内容。</p>
        </div>
        <div class="subpage-actions"><a class="btn btn-ghost" href="/"><i class="fas fa-house"></i><span>返回首页</span></a></div>
    </header>
    <div class="panel"><p>示例页面内容。</p></div>
</div>
{% endblock %}
'''


def make_id(value):
    text = re.sub(r"[^A-Za-z0-9_-]+", "-", str(value or "").strip().lower()).strip("-")
    return text or ("item-" + secrets.token_hex(2))


def split_tags(value):
    if not value:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [part.strip() for part in str(value).split(",") if part.strip()]


def require_route(route):
    route = str(route or "").strip()
    if not route.startswith("/"):
        raise SystemExit("route must start with /")
    return route


def add_card(data, quiet=False):
    cards = cfg.load_cards()
    name = data.get("name") or "新卡片"
    url = str(data.get("url") or "#")
    existing_ids = [c.get("id") for c in cards if isinstance(c.get("id"), int)]
    card_id = data.get("id") or (max(existing_ids + [0]) + 1)
    if any(str(c.get("id")) == str(card_id) for c in cards):
        raise SystemExit(f"card id already exists: {card_id}")
    card = {
        "id": card_id,
        "name": name,
        "description": data.get("description") or "示例卡片描述文本。",
        "url": url,
        "image": data.get("image") or "",
        "category": data.get("category") or "示例分类",
        "tags": split_tags(data.get("tags")),
        "icon": data.get("icon") or "🧩",
        "link_label": data.get("link_label") or "访问网站",
        "info_label": data.get("info_label") or ("新标签页" if url.startswith("http") else "站内页面"),
    }
    cards.append(card)
    cfg.save_cards(cards)
    if not quiet:
        print(f"card added: id={card_id} name={name} -> {cfg.config_path('cards.json')}")
    return card


def add_page(data, quiet=False):
    pages = cfg.load_pages()
    title = data.get("title") or data.get("name") or "示例页面"
    page_id = data.get("id") or make_id(data.get("name") or title)
    if any(p.get("id") == page_id for p in pages):
        raise SystemExit(f"page id already exists: {page_id}")
    route = require_route(data.get("route") or f"/{page_id}")
    if any(p.get("route") == route for p in pages):
        raise SystemExit(f"page route already exists: {route}")
    template_name = data.get("template") or f"{page_id}.html"
    template_path = os.path.join(cfg.TEMPLATES_DIR, template_name)
    if os.path.exists(template_path):
        raise SystemExit(f"template already exists: {template_name}")
    nav_label = data.get("nav_label") or title
    nav_icon = data.get("nav_icon") or "fa-file"
    is_full = os.path.isfile(os.path.join(cfg.TEMPLATES_DIR, "base.html"))
    if is_full:
        content = FULL_PAGE
    else:
        content = (STANDALONE_PAGE
                   .replace("__ROUTE__", route)
                   .replace("__ICON__", nav_icon)
                   .replace("__LABEL__", nav_label)
                   .replace("__PAGE_ID__", page_id))
    os.makedirs(cfg.TEMPLATES_DIR, exist_ok=True)
    with open(template_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    page = {
        "id": page_id,
        "title": title,
        "route": route,
        "template": template_name,
        "auto": True,
        "nav": {"label": nav_label, "icon": nav_icon},
    }
    pages.append(page)
    cfg.save_pages(pages)
    if not quiet:
        print(f"page added: id={page_id} route={route} template=templates/{template_name}")
    return page


def add_card_page(data, quiet=False):
    page_data = dict(data)
    page_id = page_data.get("id") or make_id(page_data.get("name") or page_data.get("title") or "page")
    page_data["id"] = page_id
    page_data.setdefault("title", page_data.get("name") or "示例页面")
    page_data.setdefault("route", "/" + page_id)
    route = require_route(page_data["route"])
    page = add_page(page_data, quiet=quiet)
    card_data = dict(data)
    card_data["url"] = route
    card_data["name"] = data.get("card_name") or data.get("name") or page_data["title"]
    card = add_card(card_data, quiet=quiet)
    if not quiet:
        print(f"card page generated: {route}")
    return page, card


def _next_module_file(folder, module_id):
    paths = cfg.list_module_files(folder)
    highest = 0
    for path in paths:
        match = re.match(r"^(\d+)", os.path.basename(path))
        if match:
            highest = max(highest, int(match.group(1)))
    filename = f"{highest + 10:02d}-{module_id}.json"
    return os.path.join(cfg.config_path(folder), filename)


def add_section(data, quiet=False):
    sections = cfg.load_sections()
    title = data.get("title") or data.get("label") or "新栏目"
    section_id = data.get("id") or make_id(title)
    if any(section.get("id") == section_id for section in sections):
        raise SystemExit(f"section id already exists: {section_id}")
    label = data.get("label") or title
    icon = data.get("icon") or "fa-circle-info"
    kicker = data.get("kicker") or "Section"
    content = data.get("content") or data.get("text") or "示例栏目文本，请编辑配置补充内容。"
    section = {
        "id": section_id,
        "nav": {"label": label, "icon": icon},
        "type": "article",
        "search": {
            "title": label,
            "url": f"/#section-{section_id}",
            "category": data.get("category") or "首页",
            "keywords": data.get("keywords") or label,
        },
        "data": {
            "kicker": kicker,
            "heading": title,
            "blocks": [{"type": "paragraph", "text": content}],
        },
    }
    path = _next_module_file("home_sections", section_id)
    cfg.write_json(path, section)
    if not quiet:
        print(f"section added: id={section_id} -> {path}")
    return section


def _parse_options(value):
    options = []
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                options.append(item)
            else:
                text = str(item)
                if "=" in text:
                    val, label = text.split("=", 1)
                    options.append({"value": val.strip(), "label": label.strip()})
                else:
                    options.append({"value": text.strip(), "label": text.strip()})
        return options
    for part in str(value or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            val, label = part.split("=", 1)
            options.append({"value": val.strip(), "label": label.strip()})
        else:
            options.append({"value": part, "label": part})
    return options


def add_setting(data, quiet=False):
    group_id = data.get("group") or "custom"
    item_id = data.get("id") or make_id(data.get("key") or data.get("label") or "setting")
    key = data.get("key") or item_id
    label = data.get("label") or "示例设置"
    setting_type = data.get("type") or "toggle"
    path, group = cfg.find_setting_group(group_id)
    if group is None:
        if os.path.isdir(cfg.config_path("settings")):
            existing = cfg.list_module_files("settings")
        else:
            existing = []
        group = {
            "id": group_id,
            "label": data.get("group_label") or "自定义设置",
            "icon": data.get("group_icon") or "fa-sliders",
            "open": True,
            "items": [],
        }
        if existing:
            highest = 0
            for file_path in existing:
                match = re.match(r"^(\d+)", os.path.basename(file_path))
                if match:
                    highest = max(highest, int(match.group(1)))
            path = os.path.join(cfg.config_path("settings"), f"{highest + 10:02d}-{group_id}.json")
        else:
            path = os.path.join(cfg.config_path("settings"), f"90-{group_id}.json")
    group.setdefault("items", [])
    if any(item.get("id") == item_id or item.get("key") == key for item in group["items"]):
        raise SystemExit(f"setting already exists: id={item_id} key={key}")
    if setting_type == "toggle":
        item = {
            "type": "toggle",
            "id": item_id,
            "key": key,
            "label": label,
            "default": bool(data.get("default", True)),
            "generic": True,
        }
        if data.get("effect_class"):
            item["effect"] = {"type": "body_class", "value": data["effect_class"]}
    elif setting_type == "segmented":
        options = _parse_options(data.get("options") or "选项一=a,选项二=b")
        item = {
            "type": "segmented",
            "id": item_id,
            "data_attr": data.get("data_attr") or key,
            "key": key,
            "label": label,
            "options": options,
            "generic": True,
            "default": data.get("default") or (options[0]["value"] if options else ""),
        }
        if data.get("effect_unit"):
            item["effect"] = {"unit": data["effect_unit"]}
    elif setting_type == "slider":
        item = {
            "type": "slider",
            "id": item_id,
            "key": key,
            "label": label,
            "min": int(data.get("min", 0)),
            "max": int(data.get("max", 100)),
            "value": int(data.get("default", 50)),
            "default": int(data.get("default", 50)),
            "step": int(data.get("step", 1)),
            "value_id": data.get("value_id") or (item_id + "Value"),
            "value_suffix": data.get("suffix") or "",
            "generic": True,
        }
    else:
        raise SystemExit(f"unsupported setting type: {setting_type}")
    group["items"].append(item)
    cfg.write_json(path, group)
    if not quiet:
        print(f"setting added: group={group_id} id={item_id} type={setting_type} -> {path}")
    return item


def apply_manifest(path):
    manifest = cfg.read_json(path, None)
    if not isinstance(manifest, dict):
        raise SystemExit(f"invalid manifest: {path}")
    results = {"cards": [], "pages": [], "sections": [], "settings": []}
    for item in manifest.get("cards", []) or []:
        results["cards"].append(add_card(item))
    for item in manifest.get("pages", []) or []:
        if item.get("with_card"):
            results["pages"].append(add_card_page(item)[0])
        else:
            results["pages"].append(add_page(item))
    for item in manifest.get("sections", []) or []:
        results["sections"].append(add_section(item))
    for item in manifest.get("settings", []) or []:
        results["settings"].append(add_setting(item))
    print(json.dumps({
        "cards": len(results["cards"]),
        "pages": len(results["pages"]),
        "sections": len(results["sections"]),
        "settings": len(results["settings"]),
    }, ensure_ascii=False))
    return results


def print_status():
    site = cfg.load_site()
    print(f"profile: {site.get('profile')}")
    print(f"base: {cfg.BASE_DIR}")
    print(f"cards: {len(cfg.load_cards())} -> {cfg.config_path('cards.json')}")
    pages = cfg.load_pages()
    print(f"pages: {len(pages)}")
    for page in pages:
        print(f"  - {page.get('id')}: {page.get('route')} -> {page.get('template')}")
    sections = cfg.load_sections()
    print(f"home_sections: {len(sections)}")
    for section in sections:
        print(f"  - {section.get('id')}: {section.get('type')}")
    settings = cfg.load_settings()
    groups = settings.get("groups", [])
    print(f"settings groups: {len(groups)}")
    for group in groups:
        names = ", ".join(str(item.get("id")) for item in group.get("items", []))
        print(f"  - {group.get('id')}: {names}")


def build_parser():
    parser = argparse.ArgumentParser(description="Site module kit")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="show configured modules")

    p = sub.add_parser("add-card", help="add a card to config/cards.json")
    p.add_argument("--name", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--url", default="#")
    p.add_argument("--category", default="示例分类")
    p.add_argument("--tags", default="")
    p.add_argument("--icon", default="🧩")
    p.add_argument("--image", default="")
    p.add_argument("--id", default=None)
    p.add_argument("--link-label", default="")
    p.add_argument("--info-label", default="")

    p = sub.add_parser("add-page", help="add a page and generate its template file")
    p.add_argument("--id", default=None)
    p.add_argument("--title", required=True)
    p.add_argument("--route", default=None)
    p.add_argument("--nav-label", default=None)
    p.add_argument("--nav-icon", default="fa-file")
    p.add_argument("--template", default=None)

    p = sub.add_parser("add-card-page", help="add a page and its card together")
    p.add_argument("--name", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--id", default=None)
    p.add_argument("--route", default=None)
    p.add_argument("--description", default="")
    p.add_argument("--category", default="示例分类")
    p.add_argument("--tags", default="")
    p.add_argument("--icon", default="🧩")
    p.add_argument("--image", default="")
    p.add_argument("--nav-icon", default="fa-file")

    p = sub.add_parser("add-section", help="add a home page section module")
    p.add_argument("--id", default=None)
    p.add_argument("--title", required=True)
    p.add_argument("--label", default=None)
    p.add_argument("--icon", default="fa-circle-info")
    p.add_argument("--kicker", default="Section")
    p.add_argument("--content", default="")
    p.add_argument("--keywords", default="")
    p.add_argument("--category", default="首页")

    p = sub.add_parser("add-setting", help="add a generic setting item")
    p.add_argument("--group", default="custom")
    p.add_argument("--group-label", default="自定义设置")
    p.add_argument("--group-icon", default="fa-sliders")
    p.add_argument("--id", default=None)
    p.add_argument("--key", default=None)
    p.add_argument("--label", required=True)
    p.add_argument("--type", choices=("toggle", "segmented", "slider"), default="toggle")
    p.add_argument("--default", default=None)
    p.add_argument("--options", default="")
    p.add_argument("--effect-class", default="")
    p.add_argument("--effect-unit", default="")
    p.add_argument("--min", type=int, default=0)
    p.add_argument("--max", type=int, default=100)
    p.add_argument("--step", type=int, default=1)
    p.add_argument("--suffix", default="")

    p = sub.add_parser("apply", help="apply a JSON manifest (cards/pages/sections/settings)")
    p.add_argument("file")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "list":
        print_status()
        return 0
    if args.command == "add-card":
        add_card({
            "id": args.id, "name": args.name, "description": args.description,
            "url": args.url, "category": args.category, "tags": args.tags,
            "icon": args.icon, "image": args.image,
            "link_label": args.link_label, "info_label": args.info_label,
        })
        return 0
    if args.command == "add-page":
        add_page({
            "id": args.id, "title": args.title, "route": args.route,
            "nav_label": args.nav_label, "nav_icon": args.nav_icon,
            "template": args.template,
        })
        return 0
    if args.command == "add-card-page":
        add_card_page({
            "id": args.id, "name": args.name, "title": args.title,
            "route": args.route, "description": args.description,
            "category": args.category, "tags": args.tags, "icon": args.icon,
            "image": args.image, "nav_icon": args.nav_icon,
        })
        return 0
    if args.command == "add-section":
        add_section({
            "id": args.id, "title": args.title, "label": args.label,
            "icon": args.icon, "kicker": args.kicker, "content": args.content,
            "keywords": args.keywords, "category": args.category,
        })
        return 0
    if args.command == "add-setting":
        default = args.default
        if args.type == "toggle":
            default = True if default is None else str(default).lower() in ("1", "true", "yes", "on")
        elif args.type == "slider" and default is not None:
            default = int(default)
        add_setting({
            "group": args.group, "group_label": args.group_label,
            "group_icon": args.group_icon, "id": args.id, "key": args.key,
            "label": args.label, "type": args.type, "default": default,
            "options": args.options, "effect_class": args.effect_class,
            "effect_unit": args.effect_unit, "min": args.min, "max": args.max,
            "step": args.step, "suffix": args.suffix,
        })
        return 0
    if args.command == "apply":
        apply_manifest(args.file)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())




