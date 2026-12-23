"""Exercise the actual Inkscape conversion offline."""
from tempfile import TemporaryDirectory
import subprocess
from process_icons import Path, SIZES, build_icons, etree

with TemporaryDirectory() as tmp:
    work = Path(tmp)
    source = work / 'input'
    source.mkdir()
    (source / 'line.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12H22"/></svg>')
    (source / "mixed.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12H22"/><circle cx="12" cy="5" r="1" fill="currentColor"/></svg>')
    output = build_icons(work, source)
    icon = etree.parse(str(output / 'line.svg')).getroot()
    for size in SIZES:
        path = icon[0].get('d' if size == 24 else f'data-d-{size}')
        assert path
        icon[0].set('d', path)
        icon.set('width', str(size))
        icon.set('height', str(size))
        probe = work / 'probe.svg'
        etree.ElementTree(icon).write(str(probe))
        height = float(subprocess.check_output(['inkscape', '--query-height', str(probe)]))
        print(size, height)
        assert abs(height - 1) < 0.01


# Release lookup: isolate credentials to the API request, never the ZIP download.
from unittest.mock import Mock, patch
from process_icons import get_latest_valid_release, download_and_extract
import io
import os
import zipfile

release = [{"tag_name": "v1.2.3", "assets": [{"name": "lucide-icons-1.2.3.zip",
            "browser_download_url": "https://github.com/lucide-icons/lucide/releases/download/v1.2.3/lucide-icons-1.2.3.zip"}]}]
response = Mock(status_code=200, headers={})
response.json.return_value = release
for token in (None, "test-token"):
    env = {"GITHUB_TOKEN": token} if token else {}
    with patch.dict(os.environ, env, clear=True), patch("process_icons.requests.get", return_value=response) as get:
        version = get_latest_valid_release()
        assert version.version == "1.2.3"
        assert get.call_args.kwargs["timeout"] == 30
        headers = get.call_args.kwargs["headers"]
        assert headers.get("Authorization") == (f"Bearer {token}" if token else None)

limit = Mock(status_code=403, headers={"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1234567890"})
with patch("process_icons.requests.get", return_value=limit) as get, patch("builtins.print") as log:
    try:
        get_latest_valid_release()
    except SystemExit as error:
        assert error.code == 1
    else:
        raise AssertionError("Rate limit must stop the update")
    assert get.call_count == 1
    assert any("rate limit reached" in str(call) for call in log.call_args_list)

with TemporaryDirectory() as tmp, patch.dict(os.environ, {"GITHUB_TOKEN": "test-token"}):
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w") as archive:
        archive.writestr("icons/example.svg", "<svg/>")
    with patch("process_icons.requests.get", return_value=Mock(content=payload.getvalue())) as get:
        assert (download_and_extract(version, Path(tmp)) / "example.svg").exists()
        get.assert_called_once_with(version.url, timeout=120)
print("Release API authentication and rate-limit tests passed")
