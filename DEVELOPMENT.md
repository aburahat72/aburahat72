# Profile dashboard

The README uses a self-contained SVG, not JavaScript embedded in the GitHub page.
The design has restrained tile pulses, a header trace, a blinking cursor and a calendar scan;
it also provides a reduced-motion fallback. Real contact and project links are in the
Markdown beneath the graphic because images themselves do not provide usable individual links.

## Render locally

Python 3.10+ (standard library only).

```sh
python3 scripts/render_dashboard.py
python3 scripts/test_dashboard.py
```

To refresh the public GitHub statistics:

```sh
python3 scripts/update_stats.py
python3 scripts/render_dashboard.py
python3 scripts/test_dashboard.py
```

The refresh uses GitHub's REST endpoints and the GraphQL contributions calendar when a
read-capable token is provided (set `GITHUB_TOKEN` in your environment; never commit it).
If GraphQL is not available it parses the public GitHub calendar; it verifies the HTML's
total against individual day counts and fails closed if data is incomplete.
No API secret is needed for a normal local public refresh. Public totals can differ
from a signed-in view that includes private contributions. Lifetime total is the
sum of each available calendar year, not the number of commits.

The scheduled GitHub Action checks the generated SVG, then refreshes the snapshot
on the default branch. It only requires the workflow's built-in GITHUB_TOKEN and
write access to contents for the refresh job. It will keep the previous committed
snapshot if the fetch fails. GitHub can cache README images, so changes may appear
after a delay. The workflow is not deployed until this PR is merged, and scheduled
runs may be disabled for inactive repositories or restricted by repository settings.

The avatar is the account's public GitHub avatar as of 2026-12-23.
The education logo is from the [Manipal University Jaipur official website](https://jaipur.manipal.edu/).
The decorative workstation is from the approved design concept.
Technology logo paths are sourced from [Simple Icons](https://simpleicons.org/), see
`assets/SIMPLE-ICONS-LICENSE.md`; generic monograms are used where no brand icon
is available. All respective trademarks belong to their owners.
