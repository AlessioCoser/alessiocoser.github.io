# Alessio Coser Website

Jekyll site published on GitHub Pages at coser.dev.

## Edit the content

Texts live in data files: change them there, not in the HTML.

| What | Where |
|---|---|
| Home: hero, "How I help teams" cards, section titles | `_data/home.yml` |
| Talks, workshops, training (and which ones show on the home) | `_data/talks.yml` |
| Experience timeline | `_data/experience.yml` |
| About page text | `pages/about.md` (Markdown) |
| About page extras (titles, button) | `_data/about.yml` |
| Contact channels and top bar social icons | `_data/contact.yml` |
| Top and footer menus | `_data/menus.yml` |
| Site title, description, CV path | `_config.yml` |
| Blog posts | `_posts/` |

Icons are the files in `_includes/icons` (Bootstrap Icons, MIT): use the file name without `.svg`.
To add one, copy it from https://icons.getbootstrap.com.
Colors: `blue`, `orange`, `green`, `yellow`, `purple`, `plum`.

## CV

The PDF is `assets/cv/alessio-coser-cv.pdf`, generated from the curriculum repository.

## Post illustrations

See `_tools/illustrations/README.md`.
