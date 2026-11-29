"""Verify final report provenance, PNGs, documentation links and optional regeneration."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote

from PIL import Image

from src.paths import ROOT
from scripts.build_report_assets import source_hash


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(regenerated=None):
    assets = ROOT / "report_assets"
    manifest = json.loads((assets / "ASSET_MANIFEST.json").read_text(encoding="utf-8"))
    for name, expected in manifest["source_sha256"].items():
        assert source_hash(ROOT / name) == expected, f"Source changed: {name}"
    assert len(manifest["tables"]) == 14
    assert len(manifest["figures"]) == 30
    assert manifest["training_performed"] is False
    for record in manifest["figures"]:
        path = assets / "figures" / record["figure"]
        assert digest(path) == record["sha256"], str(path)
        with Image.open(path) as img:
            assert img.format == "PNG" and all(abs(d - 300) < .1 for d in img.info["dpi"]), str(path)
        if record["source"].endswith(".png"):
            assert path.read_bytes() == (ROOT / record["source"]).read_bytes()
    for kind in ["architecture", "preprocessing", "hybrid"]:
        assert (assets / "figures" / f"system_{kind}.svg").is_file()
    documents = [ROOT / p for p in ["README.md", "FINAL_RESULTS.md", "RESEARCH_FINDINGS.md", "EXPERIMENT_INDEX.md", "report_assets/README.md", "report_assets/SCREENSHOT_GUIDE.md"]]
    documents += list((assets / "tables").glob("*.md"))
    links = 0
    for path in documents:
        text = path.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if target.startswith(("http:", "https:", "mailto:", "#")):
                continue
            target = unquote(target.split("#", 1)[0].strip("<>"))
            assert (path.parent / target).exists(), f"Broken relative link: {path.relative_to(ROOT)} -> {target}"
            links += 1
    guide = (assets / "SCREENSHOT_GUIDE.md").read_text(encoding="utf-8")
    captures = re.findall(r"^### (\d+)\. .* — (Essential|Optional)$", guide, re.M)
    assert [int(n) for n, _ in captures] == list(range(1, 25))
    assert sum(status == "Essential" for _, status in captures) == 15
    for section in re.split(r"^### \d+\.", guide, flags=re.M)[1:]:
        assert all(label in section for label in ["Expected:", "Filename:", "Caption:", "Report section:"])
    if regenerated:
        regenerated = Path(regenerated).resolve()
        new = json.loads((regenerated / "ASSET_MANIFEST.json").read_text(encoding="utf-8"))
        assert new == manifest, "Regenerated manifest differs"
        for record in manifest["tables"]:
            assert (assets / record["csv"]).read_bytes() == (regenerated / record["csv"]).read_bytes()
            # Source-link prefixes differ because the destination moved; table content must not.
            original = (assets / record["markdown"]).read_text(encoding="utf-8").split("\nSources:")[0]
            repeat = (regenerated / record["markdown"]).read_text(encoding="utf-8").split("\nSources:")[0]
            assert original == repeat, record["markdown"]
        for record in manifest["figures"]:
            assert digest(regenerated / "figures" / record["figure"]) == record["sha256"]
    print(f"PASS report package: 14 CSV/Markdown tables, 30 original 300-DPI PNGs, 3 SVGs, {links} local links.")
    print("PASS screenshot guide: 24 sequential entries; 15 essential / 9 optional; captions, commands/pages and chapters recorded.")
    print(f"PASS source hashes and preservation of original figures. Regeneration compared: {regenerated is not None}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regenerated", type=Path)
    verify(parser.parse_args().regenerated)
