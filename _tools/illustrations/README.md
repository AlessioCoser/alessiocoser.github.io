# Post illustrations

`gen.py` draws the post cover illustrations as SVG (one function per post, shared style).
`render.mjs` turns them into PNG at 2x, used as `image:` in the post front matter
(social previews do not read SVG). Requires Playwright.

```bash
python3 _tools/illustrations/gen.py assets/images/posts
node _tools/illustrations/render.mjs assets/images/posts assets/images/posts
```
