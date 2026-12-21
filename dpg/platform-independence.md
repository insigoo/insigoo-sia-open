# Platform independence

The community workbook uses a loopback Python standard-library server, JavaScript, local document readers and browser printing. See [deployment instructions](../README.en.md). No studio endpoint, database, SDK account or cloud key is required. Use the optional local model preview only with synthetic data.

The [Skill](../SKILL.md) needs an agent able to read local instructions. A host may require an account or send data to its own service. The [method](../METHOD.md), JSON tables, [workbook specification](../workbook/FORMAT.md) and [recomputation script](../scripts/recompute.py) are accessible independently of a particular AI platform.

Check independence by starting the community edition without a key, denying external connections, saving the fictional example, reopening it and comparing the report with the recomputation script. See [scope and open checks](../DPG.md).
