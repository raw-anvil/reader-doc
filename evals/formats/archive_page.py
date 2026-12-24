"""Replay historical benchmark bodies against the template they shipped with."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("archived_page", HERE.parents[1] / "scripts/page.py")
page = module_from_spec(spec)
spec.loader.exec_module(page)
page.TEMPLATE = HERE / "page-v1.html"
render = page.render
