# Prompt Circle Originals

The standalone skills live in [skills](skills) and the Claude Code plugins live in [plugins](plugins). The [release manifest](manifests/skills.json) records the package paths, file counts and SHA-256 digests for both. Each ZIP opens directly at the tool's root.

## Skills

- [Accounting Reconciliation](skills/accounting-reconciliation)
- [Business Flow Diagrams](skills/business-flow-diagrams)
- [CRM Inbound Orchestrator](skills/crm-inbound-orchestrator)
- [MCP App Builder](skills/mcp-app-builder)
- [OpenClaw Manager](skills/openclaw-manager)
- [Shopify Pilot](skills/shopify-pilot)
- [Website Builder and Manager](skills/website-manager)

Use the complete folder, including any scripts, references and assets. The earlier Codex Skills path for MCP App Builder remains available for existing links.

## Plugins

Add the marketplace in Claude Code, then install the plugin you need.

```text
/plugin marketplace add hollaugo/prompt-circle-marketplace
/plugin install chatgpt-apps-builder@prompt-circle-marketplace
/plugin install mcp-builder@prompt-circle-marketplace
```

The [Claude marketplace index](.claude-plugin/marketplace.json) points to the existing plugin directories. Their bundled skills stay with the plugins.

## Publishing an update

Stage reviewed source files first. For new standalone skills update the explicit inventory in `scripts/build_originals.py`. For plugins keep the marketplace and plugin manifests in sync. Run `python3 scripts/build_originals.py` from the repository root. Review the generated packages and manifest and commit them with the source files. Point the website at that commit after publication. Keep older revisions available to existing download links.
