# Raywell Lucide Icons

This fork targets karlis-vagalis/hass-lucide-icons at c6dfa352290598e502a13677e42426ae06a68d27. It registers the raywell_lucide integration independently of the upstream provider.

| Rendered square | Example icon | Source width |
| --- | --- | --- |
| 24 CSS pixels | rwl:lamp | 1 |
| 36 CSS pixels | rwl36:lamp | 2/3 |
| 48 CSS pixels | rwl48:lamp-wall-down | 1/2 |

Each generated SVG contains a default filled path and two precomputed variants. Home Assistant receives ordinary path data. Choose the namespace to match the actual icon size. Arbitrary scaling also scales the line. No renderer, CSS mask, runtime CDN or native icon overrides are needed. Use a horizontal CSS flip for the opposite lamp orientation.

## Build

Enable GitHub Actions in the fork and run Update Lucide icons on the default branch. The workflow checks the reference widths before converting the release. It requires repository contents write access to commit generated icons. Wait for its generated commit before installing. A scheduled run also checks for new icons.

For local builds, install Inkscape, Python 3, requests and lxml. Run python3 scripts/test_raywell.py followed by python3 scripts/process_icons.py from the repository root. The full build downloads the upstream Lucide release. Check that a generated SVG in custom_components/raywell_lucide/data/icons contains data-d-36 and data-d-48 before upgrading. Older files fall back to their original path.

## Recovery

Switch affected dashboards back to the original lucide: names before removing the Raywell integration. The original Lucide installation remains independent.