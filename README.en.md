# SIA · Social Impact Assessment

[中文](README.md) · [Skill and community downloads](https://github.com/insigoo/insigoo-sia-open/releases/tag/v3.5.2) · [Method](METHOD.md) · [Contribution guide](CONTRIBUTING.md)

Choose insigoo-sia for host-assisted reviews. Import the Skill ZIP with SKILL.md at its root, check the host data policy and try independently invented material first. Choose SIA-community for local self-review with no API key. Both editions use the same JSON workbook. Keep all project data and extracts out of public submissions.

## Community edition

Extract to a new directory. From it, run python3 -B start/serve.py (python on Windows) with Python 3.10+ and open the printed loopback address in a current browser. No package install, cloud key or studio backend is required for basic use. Keep the port local. The interface and assessment guidance are in Chinese.

Choose 试用虚构项目 (fictional demo), 保存可重开的底稿 (save JSON), then 保留本版，开始补证 (start revision). Update 15 to 16 successes out of 20, cite the correction and select 完整 (complete coverage) again. Confirm and preview the report. The initial result should fall below 80% and the revision should reach it. Save HTML or print to PDF. Open a saved JSON with 打开底稿. Run python3 scripts/recompute.py FILE.json to recompute minimum targets. Qualitative conclusions require human review. See workbook/FORMAT.md.

Only process authorised de-identified material. Review masking manually. Files you export contain unencrypted quotations and history. Store them outside the software directory, clear the page, close the tab, stop the server with Ctrl+C and remove unwanted copies including backups. Do not send project material in support requests.

For optional local inference, install Ollama and a local model separately. Run python3 -B start/serve.py --ai --model qwen2.5:7b with an installed model name. Use fictional material in the separate local model preview. Inspect all generated claims. Restart without --ai to recover from model errors. No AI is required in the workbook.

Check MANIFEST.sha256 against the extracted files and the archive digest against a trusted copy. Upgrade beside the existing directory and reopen a copy of the workbook. To roll back, stop the new server and restart the earlier one with the original file. See LICENSE, NOTICE.md and DPG.md for scope and limitations.
