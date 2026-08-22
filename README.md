# Designer Chase

Designer Chase is a Python command-line workbench for exploring whether a
Google Agent Development Kit agent using Gemini can generate and iteratively
improve a small static website. It reads requirements and source assets from
`resources`, writes the generated site to `.website`, and uses
Playwright/Chromium to inspect the result.

> [!WARNING]
> This is an experimental project and should not be considered production-ready.

The project was created to test a website-building agent with a narrow set of
local tools. The agent can read source files, copy assets, write generated
files, serve the generated site locally, capture screenshots, and read browser
console errors. The generated website is intentionally local and disposable:
each run clears `.website` before creating a new site.

## What It Does

The CLI generates a static website from the inputs in `resources`:

- `requirements.txt`: the requirements the agent must follow.
- `agent-catalogue.json`: the article titles, slugs, descriptions, and groups.
- `template.htm`: the skeletal HTML template.
- `baseline.css` and `baseline.js`: shared style and script assets.
- Markdown and image files for the home page, article pages, notices page, and
  sitemap page.

The agent then:

- clears `.website` and `.screenshots`
- reads the requirements and resource files
- copies required static assets into `.website`
- writes generated HTML, CSS, JavaScript, SVG, and any generated binary assets
- starts a temporary localhost HTTP server when browser review is needed
- captures timestamped screenshots under `.screenshots`
- reads browser console and page errors
- prints the number of turns used when the run finishes

Tool calls print concise debug messages to the terminal, so a run can be
inspected without reading SDK traces.

## Requirements

- Python 3.11.
- PowerShell on Windows.
- Google Gemini API credentials configured for Google ADK.
- Playwright's Chromium browser runtime for screenshot and console review.

## Setup

Create the virtual environment and install the project with development
dependencies:

```powershell
.\scripts\setup-dev.ps1
```

The setup script expects Python 3.11 at the path configured in
`scripts\setup-dev.ps1`.

Install Playwright's Chromium runtime:

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

## Running

Run the website-generation agent from the repository root:

```powershell
.\.venv\Scripts\python.exe -m designer_chase
```

The command clears `.website`, generates the static site, performs browser
review when the agent chooses to do so, and prints a final summary.

To serve the generated site in a browser:

```powershell
.\.venv\Scripts\python.exe -m launch_website
```

The helper serves `.website` over plain localhost HTTP and opens the default
browser.

## Development Checks

Run formatting, linting, type checking, and tests:

```powershell
.\scripts\check.ps1
```

This runs:

- `ruff format .`
- `ruff check .`
- `pyright`
- `pytest`

## Project Structure

```text
src/designer_chase/
  __main__.py       Package entry point for python -m designer_chase
  cli.py            Command-line entry point
  agent.py          Google ADK setup and SDK-specific tool wrappers
  file_tools.py     Framework-neutral file tool implementations
  browser_tools.py  Framework-neutral Playwright browser tools
  workspace.py      Safe resource and generated-site file operations
  server.py         Local static-file HTTP server helpers
  paths.py          Shared project paths
  debug.py          Tool-call debug output helpers

resources/
  requirements.txt
  agent-catalogue.json
  template.htm
  baseline.css
  baseline.js
  *.md
  *.jpg

tests/
  test_smoke.py
  test_launch_website.py

scripts/
  setup-dev.ps1
  check.ps1

launch_website.py
```

Generated output is written outside source control:

```text
.website/       Generated static website
.screenshots/   Browser-review screenshots
```

## Notes

The agent is model-driven, so output quality, layout choices, tool order, and
final wording can vary between runs. Gemini API calls may incur usage costs.

`agent.py` contains the Google ADK-specific code. The file and browser tool
modules are deliberately framework-neutral so a future agent framework can
reuse the same local capabilities with a different wrapper.

The agent currently uses `gemini-3.6-flash`, a stable Gemini model. That model
can generate website code and SVG markup, but it is not a raster image
generation model.

The `ALLOW_BATCH_TOOLS` flag in `agent.py` controls whether the model receives
bulk tools for reading source materials, copying standard assets, and writing
many files at once. Batch tools can reduce turn count, but single-file tools
make individual writes easier to inspect.

## Third-Party Notices

This project has direct runtime dependencies on third-party Python packages,
including `google-adk` and `playwright` (Apache-2.0). See each
package's PyPI license metadata for full license and notice terms.

## License

GNU General Public License v3.0. See the `LICENSE` file for details.
