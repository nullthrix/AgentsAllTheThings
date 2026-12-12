# Offline verification

Run from the kit checkout. These checks do not install dependencies, download
knowledge sources, contact targets, launch browsers or use live profiles.

```sh
python3 -B -m unittest discover -s tests -v
node --test tests/playwright-launcher.test.cjs
python3 -B scripts/privacy_check.py
python3 -B scripts/privacy_check.py --local-metadata
git diff --check
```

After the Intel SDK has been separately approved/installed, run the MCP
wire-protocol check with that venv's Python:

```sh
"$HOME/opencode/intel/.venv/bin/python" -B tests/smoke_intel.py
```

On Windows use the venv's `Scripts/python.exe` and PowerShell call operator.
Fixtures are synthetic; temporary state is isolated under ignored
`.test-state/` and removed by each test. The stdio test overrides both Intel
state paths and terminates only its own server process. Launcher tests use
a fake local package/executable and inspect arguments without starting it.

Coverage: config rendering, fresh/local persistence, eight MCP tool calls,
duplicate/trust/recording behavior, source allowlists, license/attribution
requirements, idempotent additive imports, body/index/archive/manifest
verification, corruption failures, owned-staging cleanup and privacy checks.

Passing these checks does **not** verify real upstream snapshots, licensing
for an operator's use, package installation, Windows/Linux runtime behavior,
actual MCP registration, browser pairing or live browser/network features.
Those remain approval-gated manual bootstrap checks in `setup.md` and
`mcp/README.md`. The privacy scan is best effort and does not scan history.
The opt-in metadata inventory includes ignored Finder/AppleDouble files and,
on macOS, Apple extended-attribute names; it is read-only and reports any
remaining candidates rather than assuming a deletion succeeded.
