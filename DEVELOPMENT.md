# Editable GitHub profile

The real profile is `README.md`, not a screenshot or dashboard SVG.
Edit headings, technology badge labels/URLs, projects, contact information,
education, or the portfolio link directly in Markdown.

The only generated README content is between the
`PROFILE-STATS:START` and `PROFILE-STATS:END` HTML comments.
Do not remove or duplicate these markers. The refresh leaves all user edits
outside the block untouched. The separate activity chart is a genuine public
contribution calendar, not artwork.

## Local validation

Python 3.10+ with the standard library is sufficient:

```sh
python3 scripts/render_stats.py
python3 scripts/test_profile.py
```

To refresh the public totals before committing:

```sh
python3 scripts/update_stats.py
python3 scripts/render_stats.py
python3 scripts/test_profile.py
```

Public API metadata supplies repositories, received stars and followers.
The documented GitHub GraphQL contribution calendar is used with a permitted
GitHub token; a checked public-calendar HTML fallback is used otherwise.
The updater checks that individual days match the rolling total and rejects
incomplete data rather than replacing the previous valid snapshot.

The scheduled workflow uses GitHub Actions' built-in token; its refresh job
only needs repository contents write access. It runs after merge to `main`,
not on pull requests. No personal access token is required for a normal public
refresh. If a network/API request fails, prior committed stats stay visible.
Scheduled runs can be disabled by GitHub repository settings.

The profile uses individual Shields.io badge images and the Readme Typing SVG
service; if an external service is unavailable, the Markdown text and badge
alt labels remain readable. The small contribution chart is generated locally.
GitHub controls README colors and layout; custom page-wide CSS and JavaScript
are not required.

The bundled avatar is the account's public GitHub photo and the Manipal logo
is from the [university website](https://jaipur.manipal.edu/).
The technology logos identify the technologies; all trademarks belong to
their respective owners.

## Robotics theme

The original animated banner is generated from `assets/robotics-header.svg.in`.
Its colors, robot shapes, circular portrait frame, and CSS keyframes are
editable in that template. To replace the photo, update `assets/avatar.jpeg`
with a JPEG, adjust the image crop in the template if necessary, then run
`python3 scripts/render_banner.py`. Commit the template and generated SVG.
The photo is embedded so GitHub can render it inside the SVG without loading
external resources. It is a
standalone illustration rather than a screenshot of the profile. The
robotics illustration supports reduced-motion preferences and has no
JavaScript or external resources; actual project descriptions and statistics
remain editable Markdown.
