# Platform independence

## What the package is made of

insigoo-sia is a set of files. It contains no executable of its own, no installer, no account system and no vendor SDK.

| Part | Content | Dependencies |
|---|---|---|
| `SKILL.md` and `references/*.md` | Instructions and rules, written in Markdown | None |
| `references/l2-scoring-machine-readable.json`, `references/d-line-scoring-machine-readable.json` | Scoring tables | None |
| `templates/sia-report.html` | Report template | None |
| `scripts/sia-to-pdf.py` | Converts the HTML report to PDF | Python 3, Playwright, Chromium (optional; see below) |
| `server/calc.ts` | Counterfactual calculations, pure functions | A TypeScript compiler (optional) |
| `server/README.md`, `.env.example` | Interface specification for the optional server | None |

The script and the template make no network requests. `scripts/sia-to-pdf.py` uses Playwright to render a local HTML file. `calc.ts` has no imports.

## The AI model

**The one mandatory runtime is an AI assistant with a large language model.** insigoo-sia does not include a model and does not call a model API itself. The AI assistant that the user already uses reads the instruction files and produces the assessment.

This dependency is real and we state it plainly:

- **Nothing in the package is tied to a model or a vendor.** The instructions are plain text. The package contains no API endpoint, model name, vendor parameter or SDK import.
- **Switching model is a configuration change, not a change to the package.** The same files work with any AI assistant that accepts instruction files or into which the files can be pasted. This includes assistants that run open-weight models locally. No file in the package needs to be modified.
- **The tool works offline with a local model.** With an assistant that runs an open-weight model on the user's own machine, no network connection is needed.
- **The documented host is WorkBuddy.** The Chinese README documents use with WorkBuddy, a Chinese AI assistant. The L2 assessment workflow has also been run end to end on three real projects through the same instruction files (see the case study in `references/l3/`).
- **Results depend on the model.** The quality of an assessment varies with the model that runs it. The agreement figures published in this repository were obtained with hosted models. We have not published agreement figures for open-weight models, and we do not claim them.

## Optional components

| Component | Licence | Required? | What happens without it |
|---|---|---|---|
| Chromium, through Playwright | BSD-style (Chromium); Apache-2.0 (Playwright) | No | Reports are delivered in Markdown or HTML instead of PDF |
| PostgreSQL, for the optional server | PostgreSQL Licence | No | The tool runs fully. Only the comparison with an existing project database is unavailable |
| Model Context Protocol (MCP) SDK | MIT | No | The optional server is not connected. The evaluation is unchanged |
| TypeScript compiler | Apache-2.0 | No | `calc.ts` is not compiled. The calculations are described in the documents and can be done by hand |

All of these are open source.

## Closed components

The package does not bundle or require any closed component.

**Hosted AI assistants and their models may be proprietary.** Whether they are is a matter of the user's choice of assistant, not of insigoo-sia. They can be replaced by an assistant running an open-weight model without any change to the files in this repository.

**The production server source code is not yet published.** The optional server component is described in [`server/README.md`](../server/README.md) by its interface, field list and calculation kernel. The full source of the maintainers' own deployment is not yet public because it contains credentials and internal network addresses that have not been removed yet. It is not required to use insigoo-sia. A user who wants the optional server can build one from the published interface specification and connect it to their own data.

## How a reviewer can check this

1. Search the repository for `http`, `api`, `key` and `token`. The only addresses are documentation links and the maintainer's contact address.
2. Open [`SKILL.md`](../SKILL.md). It contains instructions in natural language only.
3. Open [`scripts/sia-to-pdf.py`](../scripts/sia-to-pdf.py) and [`server/calc.ts`](../server/calc.ts). Neither makes a network request; `calc.ts` has no imports.
