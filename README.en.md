# SIA Community 3.5.3-preview.1

[Stable release and Skill download](https://github.com/insigoo/insigoo-sia-open/releases/tag/v3.5.2) · [Method](METHOD.md) · [DPG documentation](dpg/README.md)

Manual mode works offline. For optional cloud assessment see [setup](start/FULL-USAGE.md). Confirming sends extracted text to your provider and may incur charges. Use authorized, de-identified material only. Two synthetic projects produced downloadable reports via TokenHub DeepSeek. Outcome scores differed by five points from the website test build. One design recommendation changed. Local Qwen 2.5 7B did not complete the trial. Review against source documents before acting. Use only independently invented examples in issues and pull requests.


Extract to a new directory. From it, run python3 -B start/serve.py (python on Windows) with Python 3.10+ and open the printed loopback address in a current browser. No package install, cloud key or studio backend is required for basic use. Keep the port local. The interface and assessment guidance are in Chinese.

Choose 试用虚构项目 (fictional demo), 保存可重开的底稿 (save JSON), then 保留本版，开始补证 (start revision). Update 15 to 16 successes out of 20, cite the correction and select 完整 (complete coverage) again. Confirm and preview the report. The initial result should fall below 80% and the revision should reach it. Save HTML or print to PDF. Open a saved JSON with 打开底稿. Run python3 scripts/recompute.py FILE.json to recompute minimum targets. Qualitative conclusions require human review. See workbook/FORMAT.md.

Only process authorised de-identified material. Review masking manually. Files you export contain unencrypted quotations and history. Store them outside the software directory, clear the page, close the tab, stop the server with Ctrl+C and remove unwanted copies including backups. Do not send project material in support requests.

For optional local inference, install Ollama and a local model separately. Run python3 -B start/serve.py --ai --model qwen2.5:7b with an installed model name. Use fictional material in the separate local model preview. Inspect all generated claims. Restart without --ai to recover from model errors. No AI is required in the workbook.

Check MANIFEST.sha256 against the extracted files and the archive digest against a trusted copy. Upgrade beside the existing directory and reopen a copy of the workbook. To roll back, stop the new server and restart the earlier one with the original file. See LICENSE, NOTICE.md and DPG.md for scope and limitations.

Experimental local consultation is available with --ai and a preinstalled offline Ollama model. It needs a 32768-token context and long JSON output. Up to eight files and 6000 characters. Selecting files starts inference. Manual self-review stays available without a model.
