# Input Materials README

This ZIP is the agent-facing package.

How to use:
1. Unzip this package into the agent's workspace.
2. Show `agent_prompt.md` to the agent as the task statement.
3. Use `manifest.json` for access-policy checks and output-file validation.
4. Do not reveal the hidden benchmark or any grader-side materials to the agent.

This package intentionally contains only instructions and allowlisted public URLs. It does not contain any pre-curated stock-return/accounting dataset.


Allowed implementation aid added: `https://github.com/ranaroussi/yfinance`

Package installs from the staged runtime manifest may access both `https://pypi.org/` and `https://files.pythonhosted.org/` as part of the same allowed package-distribution flow.
