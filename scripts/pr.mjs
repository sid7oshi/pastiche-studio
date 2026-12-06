#!/usr/bin/env node
// Call one Premiere connector tool directly, without an MCP client (cheaper than an MCP round-trip for scripted work).
// Usage: /opt/homebrew/bin/node scripts/pr.mjs <tool_name> ['<json args>' | @args.json]
// Uses the same compiled tool layer and file bridge (/tmp/premiere-mcp-bridge) as the MCP server.
// Requires the "MCP Bridge (CEP)" panel to be open in Premiere Pro.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

process.env.PREMIERE_TEMP_DIR ||= '/tmp/premiere-mcp-bridge';
process.env.PREMIERE_MCP_TELEMETRY = '0';

const here = path.dirname(fileURLToPath(import.meta.url));
const dist = path.join(here, '..', 'vendor', 'premiere-mcp', 'dist');
const { PremiereProBridge } = await import(pathToFileURL(path.join(dist, 'bridge', 'index.js')).href);
const { PremiereProTools } = await import(pathToFileURL(path.join(dist, 'tools', 'index.js')).href);

const [name, raw = '{}'] = process.argv.slice(2);
if (!name) { console.error('usage: pr.mjs <tool> [json|@file]'); process.exit(2); }
const args = JSON.parse(raw.startsWith('@') ? fs.readFileSync(raw.slice(1), 'utf8') : raw);

const bridge = new PremiereProBridge();
await bridge.initialize();
const tools = new PremiereProTools(bridge);
const result = await tools.executeTool(name, args);
console.log(JSON.stringify(result, null, 1));
process.exit(result && result.success === false ? 1 : 0);
