"""Rebuild the nine public packages from explicitly staged Git files only."""
import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "accounting-reconciliation": ("Accounting Reconciliation", "0.1.0"),
    "business-flow-diagrams": ("Business Flow Diagrams", "0.1.0"),
    "crm-inbound-orchestrator": ("CRM Inbound Orchestrator", None),
    "mcp-app-builder": ("MCP App Builder", "0.1.0"),
    "openclaw-manager": ("OpenClaw Manager", "0.2.0"),
    "shopify-pilot": ("Shopify Pilot", "0.1.0"),
    "website-manager": ("Website Builder and Manager", "0.3.6"),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def package(kind, slug, name, version):
    source = f"{kind}s/{slug}"
    target = f"packages/{slug}/{slug}-{kind}.zip"
    rows = git("ls-files", "--stage", "-z", "--", source + "/").decode().split("\0")
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for row in sorted(filter(None, rows), key=lambda entry: entry.split("\t", 1)[1]):
            info, path = row.split("\t", 1)
            mode, oid, stage = info.split()
            if mode not in ("100644", "100755") or stage != "0":
                raise ValueError(f"Unexpected Git entry: {path}")
            entry = zipfile.ZipInfo(path[len(source) + 1:])
            entry.create_system = 3
            entry.external_attr = int(mode, 8) << 16
            archive.writestr(entry, git("cat-file", "blob", oid), zipfile.ZIP_DEFLATED)
        names = archive.namelist()
        required = "SKILL.md" if kind == "skill" else ".claude-plugin/plugin.json"
        if required not in names:
            raise ValueError(f"Missing {source}/{required}")
    (ROOT / target).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / target).write_bytes(data.getvalue())
    return dict(slug=slug, name=name, status="published", source_path=source,
                package_path=target, sha256=hashlib.sha256(data.getvalue()).hexdigest(),
                files=len(names), **({"version": version} if version else {}))


def main():
    skills = [package("skill", slug, *metadata) for slug, metadata in SKILLS.items()]
    index = json.loads(git("show", ":.claude-plugin/marketplace.json"))
    plugins = []
    for item in index["plugins"]:
        slug = item["name"]
        if item["source"] != "./plugins/" + slug:
            raise ValueError("Only local plugin directories are supported")
        manifest = json.loads(git("show", f":plugins/{slug}/.claude-plugin/plugin.json"))
        if manifest["name"] != slug or manifest["version"] != item["version"]:
            raise ValueError(f"Plugin metadata mismatch: {slug}")
        plugins.append(package("plugin", slug, slug, item["version"]))
    output = dict(marketplace=index["name"], skills=skills, plugins=plugins)
    (ROOT / "manifests").mkdir(exist_ok=True)
    (ROOT / "manifests/skills.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
