from __future__ import annotations

import copy
import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(BASE_DIR, "config")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

DEFAULT_SITE = {
    "profile": "template",
    "brand": {"title": "示例站点", "subtitle": "Sample Site", "icon": "fa-cube"},
    "meta": {
        "title": "示例站点 · 模板页面",
        "description": "示例页面描述文本。",
        "theme_color": "#f4f4f9",
        "dark_color": "#14131f",
    },
    "footer": {"lines": [], "version": "1.0.0"},
    "home": {"active_section": "home"},
}

SKIP_TEXT_KEYS = {
    "id", "icon", "url", "href", "src", "image", "class", "style",
    "onclick", "onerror", "data_attr", "container_id", "variant",
    "type", "from", "value", "key", "group", "preset", "summary_id",
}


def config_path(*parts: str) -> str:
    return os.path.join(CONFIG_DIR, *parts)


def read_json(path: str, default=None):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return copy.deepcopy(default)


def write_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def merge_dict(base: dict, override: dict) -> dict:
    result = copy.deepcopy(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge_dict(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def load_site() -> dict:
    data = read_json(config_path("site.json"), {})
    return merge_dict(DEFAULT_SITE, data if isinstance(data, dict) else {})


def save_site(data: dict) -> None:
    write_json(config_path("site.json"), data)


def load_cards() -> list:
    data = read_json(config_path("cards.json"), {"cards": []})
    if isinstance(data, dict):
        cards = data.get("cards", [])
    elif isinstance(data, list):
        cards = data
    else:
        cards = []
    return [item for item in cards if isinstance(item, dict)]


def save_cards(cards: list) -> None:
    write_json(config_path("cards.json"), {"cards": cards})


def load_pages() -> list:
    data = read_json(config_path("pages.json"), {"pages": []})
    pages = data.get("pages", []) if isinstance(data, dict) else data
    return [item for item in pages if isinstance(item, dict)]


def save_pages(pages: list) -> None:
    write_json(config_path("pages.json"), {"pages": pages})


def list_module_files(folder: str) -> list:
    directory = config_path(folder)
    if not os.path.isdir(directory):
        return []
    return [
        os.path.join(directory, name)
        for name in sorted(os.listdir(directory))
        if name.endswith(".json") and os.path.isfile(os.path.join(directory, name))
    ]


def load_sections() -> list:
    sections = []
    for path in list_module_files("home_sections"):
        data = read_json(path, None)
        if isinstance(data, dict) and data.get("id"):
            sections.append(data)
    return sections


def load_settings() -> dict:
    groups = []
    for path in list_module_files("settings"):
        data = read_json(path, None)
        if isinstance(data, dict) and data.get("id"):
            data.setdefault("items", [])
            groups.append(data)
    return {"groups": groups}


def find_setting_group(group_id: str):
    for path in list_module_files("settings"):
        data = read_json(path, None)
        if isinstance(data, dict) and data.get("id") == group_id:
            return path, data
    return None, None


def get_page(page_id: str):
    for page in load_pages():
        if page.get("id") == page_id:
            return page
    return None


def page_for_template(template_name: str):
    matches = [p for p in load_pages() if p.get("template") == template_name]
    return matches[0] if len(matches) == 1 else None


def page_context(page_id: str) -> dict:
    page = get_page(page_id) or {}
    nav = page.get("nav") or {}
    site = load_site()
    meta = site.get("meta") or {}
    return {
        "page_id": page.get("id", page_id),
        "page_title": page.get("title") or meta.get("title", ""),
        "page_name": nav.get("label") or page.get("name") or page.get("title") or "",
        "page_icon": nav.get("icon") or page.get("icon") or "fa-file",
        "page_url": page.get("route") or page.get("url") or "/",
        "page": page,
    }


def base_context() -> dict:
    site = load_site()
    cards = load_cards()
    pages = load_pages()
    sections = load_sections()
    settings = load_settings()
    return {
        "site": site,
        "cards": cards,
        "websites": cards,
        "pages": pages,
        "home_sections": sections,
        "settings": settings,
        "frontend_config": {
            "site": site,
            "pages": pages,
            "settings": settings,
        },
    }


def merge_context(context=None, template_name: str | None = None,
                  page_id: str | None = None) -> dict:
    ctx = base_context()
    page = get_page(page_id) if page_id else (
        page_for_template(template_name) if template_name else None
    )
    if page:
        ctx.update(page_context(page["id"]))
    if context:
        ctx.update(context)
    return ctx


def iter_auto_pages() -> list:
    return [
        page for page in load_pages()
        if page.get("auto") and page.get("route") and page.get("template")
    ]


def collect_text(value, key: str | None = None) -> str:
    parts: list[str] = []

    def walk(item, name=None):
        if isinstance(item, str):
            if name in SKIP_TEXT_KEYS:
                return
            if name == "html":
                parts.append(re.sub(r"<[^>]+>", " ", item))
            else:
                parts.append(item)
        elif isinstance(item, dict):
            for child_key, child in item.items():
                walk(child, child_key)
        elif isinstance(item, list):
            for child in item:
                walk(child, name)

    walk(value, key)
    return re.sub(r"\s+", " ", " ".join(parts)).strip()

