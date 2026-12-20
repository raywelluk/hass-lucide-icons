# Raywell Lucide Icons

A fork of [hass-lucide-icons](https://github.com/karlis-vagalis/hass-lucide-icons) with three nominal 1px weights generated from the original Lucide vectors. Icons are served locally by Home Assistant.

| Icon size | Example |
| --- | --- |
| 24px | `lucide:lamp` |
| 36px | `lucide36:lamp` |
| 48px | `lucide48:lamp-wall-down` |

Choose the prefix matching the rendered width. Paths scale proportionally at other sizes. The integration does not modify native icons or patch the frontend.

## Installation

After a successful **Update Lucide icons** build, add `raywelluk/hass-lucide-icons` as a custom Integration repository in Marketplace or HACS. The fork shares the upstream `lucide_icons` domain. Back up your configuration and switch providers before installing. Do not manage the same directory with two updaters.

Install the generated revision, restart Home Assistant and add **Raywell Lucide Icons** if there is no existing entry. Refresh the browser before testing. See [build and recovery](RAYWELL.md) and [licence](LICENSE).
