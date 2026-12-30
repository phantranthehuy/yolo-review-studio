# YOLO Review Studio

A static web application for reviewing and correcting YOLO bounding-box annotations. Compare annotation sets, inspect quality-control findings, distribute images for review, and merge reviewers' results.

## Run locally

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://localhost:8000). Load images and labels in section 01. Load the full group assignment manifest in section 07 before distributing work.

## Project structure

| Directory | Purpose |
| --- | --- |
| [src](src) | HTML template and application JavaScript and CSS. |
| [config](config) | Theme definitions. |
| [public](public) | Source images and icons. |
| [dist](dist) | Built static site. |
| [tools](tools) | Build script. |
| [tests](tests) | Assignment and manifest routing tests. |
| [docs/archive](docs/archive) | Historical guides and release notes in Vietnamese. |

Edit the source, then run `python3 tools/build.py`. Commit both the source and generated pages to keep the root site and `dist/` in sync.

## Tests

```sh
node --test tests/assignmentEngine.test.cjs
python3 -m pip install playwright beautifulsoup4
python3 -m playwright install chromium
python3 tests/manifestRouter.browser.py
```

[Original Vietnamese quick start](docs/archive/quick-start.vi.md)
