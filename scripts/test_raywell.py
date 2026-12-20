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
