from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader, select_autoescape

from site_config import iter_auto_pages, merge_context

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

jinja2_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html", "xml"]),
)

app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def render_template(template_name: str, context: dict | None = None,
                    page_id: str | None = None) -> HTMLResponse:
    template = jinja2_env.get_template(template_name)
    ctx = merge_context(context, template_name=template_name, page_id=page_id)
    return HTMLResponse(template.render(**ctx))


@app.get("/", response_class=HTMLResponse)
async def index():
    return render_template("index.html", page_id="index")


def _register_auto_pages() -> None:
    existing = {getattr(route, "path", None) for route in app.routes}
    for page in iter_auto_pages():
        route_path = page["route"]
        if route_path in existing:
            continue

        async def endpoint(_page=page):
            return render_template(_page["template"], page_id=_page["id"])

        app.add_api_route(route_path, endpoint, response_class=HTMLResponse, methods=["GET"])
        existing.add(route_path)


_register_auto_pages()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000)
