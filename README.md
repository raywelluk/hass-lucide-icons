# Raywell Lucide Icons

A fork of [hass-lucide-icons](https://github.com/karlis-vagalis/hass-lucide-icons) with three nominal 1px weights generated from the original Lucide vectors. Icons are served locally by Home Assistant.

| Icon size | Example |
| --- | --- |
| 24px | `rwl:lamp` |
| 36px | `rwl36:lamp` |
| 48px | `rwl48:lamp-wall-down` |

Choose the prefix matching the rendered width. Paths scale proportionally at other sizes. The integration does not modify native icons or patch the frontend.

## Installation

Add `raywelluk/hass-lucide-icons` as an Integration repository in Marketplace or HACS. Install **Raywell Lucide Icons**, then add it in Devices & services. Restart Home Assistant if required and refresh the browser. The domain `raywell_lucide` and the three icon prefixes are separate from the upstream pack. Both can stay installed.

See [build and recovery](RAYWELL.md) and [licence](LICENSE).
