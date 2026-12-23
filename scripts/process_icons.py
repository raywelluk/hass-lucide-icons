#!/usr/bin/env python3
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path


import requests
from lxml import etree

GITHUB_REPO = "lucide-icons/lucide"
ROOT = Path(__file__).parents[1]
WORKSPACE = ROOT / ".tmp"
DESTINATION = ROOT / "custom_components/raywell_lucide/data/icons"


@dataclass
class Version:
    version: str
    url: str


def setup_workspace() -> None:
    WORKSPACE.mkdir(parents=True, exist_ok=True)


def setup_version_workspace(version: Version) -> Path:
    folder = WORKSPACE / version.version
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def get_latest_valid_release() -> Version:
    print("Searching for latest release with valid assets...")
    url = f"https://api.github.com/repos/{GITHUB_REPO}/releases"

    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        resp = requests.get(url, headers=headers, timeout=30)
        if resp.status_code == 429 or (
            resp.status_code == 403
            and (resp.headers.get("X-RateLimit-Remaining") == "0"
                 or resp.headers.get("Retry-After"))
        ):
            print("GitHub API rate limit reached; leaving existing icons unchanged.")
            if resp.headers.get("Retry-After"):
                print(f"Retry after {resp.headers['Retry-After']} seconds.")
            elif resp.headers.get("X-RateLimit-Reset"):
                print(f"Rate limit resets at Unix time {resp.headers['X-RateLimit-Reset']}.")
            sys.exit(1)
        resp.raise_for_status()
        releases = resp.json()
    except Exception as e:
        print(f"Error fetching releases: {e}")
        sys.exit(1)

    for release in releases:
        tag = release["tag_name"]
        version = tag.lstrip("v")
        assets = release.get("assets", [])

        target_asset = None
        for asset in assets:
            if asset["name"] == f"lucide-icons-{version}.zip":
                target_asset = asset
                break
            # Fallback: strict match failed, try loose match
            elif asset["name"].startswith("lucide-icons-") and asset["name"].endswith(
                ".zip"
            ):
                target_asset = asset
                break

        if target_asset:
            print(f"Found valid release: {tag}")
            return Version(version, target_asset["browser_download_url"])

    print(
        "Error: No release found with a valid 'lucide-icons-*.zip' asset in the last 30 releases."
    )
    sys.exit(1)


def download_and_extract(version: Version, workspace: Path) -> Path:
    zip_path = workspace / "lucide-icons.zip"
    raw_output = workspace / "raw"

    if not zip_path.exists():
        print(f"Downloading {version.url}...")
        r = requests.get(version.url, timeout=120)
        r.raise_for_status()
        zip_path.write_bytes(r.content)

    if raw_output.exists():
        shutil.rmtree(raw_output)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(raw_output)

    return raw_output / "icons"


SIZES = (24, 36, 48)
SVG = "{http://www.w3.org/2000/svg}"


def run_inkscape(icon_dir: Path):
    # Keep the input files untouched. Process bounded batches without a shell.
    actions = ("select-all;selection-ungroup;select-all;selection-ungroup;"
               "select-all;object-stroke-to-path;object-set-attribute:stroke-width,0;"
               "select-all;selection-ungroup;select-all;selection-ungroup;select-all;path-union;object-set-attribute:stroke-width,0;")
    files = sorted(icon_dir.glob("*.svg"))
    for i in range(0, len(files), 100):
        subprocess.run(["inkscape", "--actions=" + actions, "--export-plain-svg",
                        "--export-type=svg", "--export-overwrite",
                        *[str(f.resolve()) for f in files[i:i + 100]]],
                       check=True, timeout=300)


def build_icons(workspace: Path, source: Path):
    files = sorted(source.glob("*.svg"))
    if not files:
        raise ValueError("Lucide source directory has no SVG files")
    out = workspace / "output"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    for size in SIZES:
        stage = workspace / f"width-{size}"
        if stage.exists():
            shutil.rmtree(stage)
        stage.mkdir()
        width = format(24 / size, ".10g")
        for file in files:
            tree = etree.parse(str(file), parser)
            root = tree.getroot()
            if root.get("viewBox", "").split() != ["0", "0", "24", "24"]:
                raise ValueError(f"Unexpected viewBox in {file}")
            root.set("stroke-width", width)
            for element in root.iterdescendants():
                if "stroke-width" in element.attrib:
                    element.set("stroke-width", width)
            tree.write(str(stage / file.name), encoding="utf-8")
        run_inkscape(stage)
        for file in files:
            svg = etree.parse(str(stage / file.name), parser).getroot()
            paths = list(svg.iter(SVG + "path"))
            if len(paths) != 1 or not paths[0].get("d") or paths[0].get("transform"):
                raise ValueError(f"Expected one flattened path in {file} at {size}px")
            dest = out / file.name
            if size == 24:
                meta_file = file.with_suffix(".json")
                meta = json.loads(meta_file.read_text()) if meta_file.exists() else {}
                icon = etree.Element(SVG + "svg", nsmap={None: SVG[1:-1]})
                icon.set("viewBox", "0 0 24 24")
                icon.set("fill", "currentColor")
                for attr in ("tags", "categories"):
                    icon.set(attr, ",".join(meta.get(attr, [])))
                etree.SubElement(icon, SVG + "path", d=paths[0].get("d"))
            else:
                icon = etree.parse(str(dest), parser).getroot()
                icon[0].set(f"data-d-{size}", paths[0].get("d"))
            etree.ElementTree(icon).write(str(dest), encoding="utf-8")
    return out


def main():
    setup_workspace()

    version = get_latest_valid_release()
    workspace = setup_version_workspace(version)

    icon_dir = download_and_extract(version, workspace)
    output_dir = build_icons(workspace, icon_dir)

    shutil.copytree(output_dir, DESTINATION, dirs_exist_ok=True)

    version_file = ROOT / ".tmp" / "icon_version.txt"
    version_file.write_text(version.version)

    print(f"Successfully processed Lucide icons v{version.version}")


if __name__ == "__main__":
    main()
