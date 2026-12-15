from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader, select_autoescape

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

jinja2_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html", "xml"]),
)

app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

TEMPLATE_CARD = {
    "name": "模板卡片",
    "description": "示例卡片描述文本，可替换为实际内容。",
    "category": "示例分类",
    "tags": ["示例标签", "模板"],
    "url": "#",
    "icon": "🧩",
}


@app.get("/", response_class=HTMLResponse)
async def index():
    template = jinja2_env.get_template("index.html")
    return HTMLResponse(template.render(card=TEMPLATE_CARD))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000)
