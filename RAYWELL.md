# Raywell Lucide Icons

This fork targets karlis-vagalis/hass-lucide-icons at c6dfa352290598e502a13677e42426ae06a68d27. It keeps the lucide_icons integration domain. Use one provider for this domain at a time.

| Rendered square | Example icon | Source width |
| --- | --- | --- |
| 24 CSS pixels | lucide:lamp | 1 |
| 36 CSS pixels | lucide36:lamp | 2/3 |
| 48 CSS pixels | lucide48:lamp-wall-down | 1/2 |

Each generated SVG contains a default filled path and two precomputed variants. Home Assistant receives ordinary path data. Choose the namespace to match the actual icon size. Arbitrary scaling also scales the line. No renderer, CSS mask, runtime CDN or native icon overrides are needed. Use a horizontal CSS flip for the opposite lamp orientation.

## Build

Apply the patch at the upstream revision with git apply --check followed by git apply. Enable GitHub Actions in the fork and run Update Lucide icons on the default branch. The workflow checks the reference widths before converting the release. It requires repository contents write access to commit generated icons. Wait for its generated commit before installing. A scheduled run also checks for new icons.

For local builds, install Inkscape, Python 3, requests and lxml. Run python3 scripts/test_raywell.py followed by python3 scripts/process_icons.py from the repository root. The full build downloads the upstream Lucide release. Check that a generated SVG in custom_components/lucide_icons/data/icons contains data-d-36 and data-d-48 before upgrading. Older files fall back to their original path.

## Deployment and recovery

Back up the previous custom_components/lucide_icons directory and dashboard configuration. Replace the integration from the generated fork build, restart Home Assistant, then reload the browser. Test all three sizes before removing dashboard masks. Existing lucide: references remain valid. To revert, restore the dashboard and the previous integration directory, restart and refresh.

## Local verification

Inkscape 1.4 measured a horizontal reference stroke of 1.000, 1.00195 and 1.000 CSS pixels respectively. A local Qt WebEngine fixture served the six supplied Lucide examples and the reference line. All 21 path lookups passed with seven file requests. The samples are for inspection only. This patch archive does not contain a full generated icon catalogue.
