#!/usr/bin/env node
/**
 * Clone starter.mcp into a new MCP Server — one command, zero manual edits.
 *
 * Usage:
 *   node clone.js <name> [port]
 *
 * Examples:
 *   node clone.js pr-budget         → Creates ../pr-budget.mcp/ on port 5170
 *   node clone.js pr-tax 5175       → Creates ../pr-tax.mcp/ on port 5175
 *   node clone.js kn-asset 5180     → Creates ../kn-asset.mcp/ on port 5180
 *
 * What it does:
 *   1. Copy starter.mcp → {name}.mcp/
 *   2. Rename starter.mcp.csproj → {name}.mcp.csproj
 *   3. Rename Tools/StarterTool.cs & Prompts/StarterPrompts.cs
 *   4. Replace all "starter" references with the new name
 *   5. Update port in launchSettings.json, Dockerfile, Program.cs, appsettings.json
 *   6. Update appsettings.json (server name, api key, port)
 *   7. Clean up: bin/, obj/, .git/, clone.js
 */

const fs   = require('fs');
const path = require('path');

// ─── Parse arguments ────────────────────────────────────────────────────────

const [, , name, portStr] = process.argv;

if (!name) {
  console.log(`
  Usage:  node clone.js <name> [port]

  Examples:
    node clone.js pr-budget
    node clone.js pr-tax 5175
    node clone.js kn-asset 5180

  Arguments:
    name   lowercase, hyphens allowed (e.g., pr-budget, pr-tax, kn-asset)
    port   optional port number (default: 5170)
  `);
  process.exit(1);
}

if (!/^[a-z][a-z0-9-]*$/.test(name)) {
  console.error(`\n  ❌ Name must be lowercase letters, numbers, and hyphens only.\n     Example: pr-budget, pr-tax, kn-asset\n`);
  process.exit(1);
}

const port = portStr ? parseInt(portStr, 10) : 5170;
if (isNaN(port) || port < 1024 || port > 65535) {
  console.error(`\n  ❌ Port must be between 1024 and 65535.\n`);
  process.exit(1);
}

// ─── Derive names ───────────────────────────────────────────────────────────

// pr-budget → PrBudget (PascalCase)
const toPascal = str => str
  .split('-')
  .map(s => s.charAt(0).toUpperCase() + s.slice(1))
  .join('');

// pr-budget → pr_budget_mcp (C# namespace)
const toNamespace = str => str.replace(/-/g, '_') + '_mcp';

const folderName       = `${name}.mcp`;
const namespace        = toNamespace(name);
const pascalName       = toPascal(name);
const displayName      = `${pascalName} MCP Server`;
const csprojName       = `${name}.mcp.csproj`;
const dllName          = `${name}.mcp.dll`;
const toolClassName    = `${pascalName}Tool`;
const promptClassName  = `${pascalName}Prompts`;
const serverName       = `${name}-mcp`;

// ─── Validate target ────────────────────────────────────────────────────────

const starterDir = __dirname;
const parentDir  = path.dirname(starterDir);
const targetDir  = path.join(parentDir, folderName);

if (fs.existsSync(targetDir)) {
  console.error(`\n  ❌ Folder already exists: ${folderName}/\n`);
  process.exit(1);
}

// ─── Show plan ──────────────────────────────────────────────────────────────

console.log(`
  ┌──────────────────────────────────────────────────────┐
  │  🚀  Clone Starter MCP Server                        │
  ├──────────────────────────────────────────────────────┤
  │  name         ${name.padEnd(39)}│
  │  folder       ${folderName.padEnd(39)}│
  │  namespace    ${namespace.padEnd(39)}│
  │  .csproj      ${csprojName.padEnd(39)}│
  │  Tool class   ${toolClassName.padEnd(39)}│
  │  Prompt class ${promptClassName.padEnd(39)}│
  │  HTTP Port    ${String(port).padEnd(39)}│
  └──────────────────────────────────────────────────────┘
`);

// ─── Step 1: Copy folder ────────────────────────────────────────────────────

function copyDirSync(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const srcPath  = path.join(src, entry.name);
    const destPath = path.join(dest, entry.name);
    if (entry.isDirectory()) {
      copyDirSync(srcPath, destPath);
    } else {
      fs.copyFileSync(srcPath, destPath);
    }
  }
}

console.log(`  📁 Copying starter.mcp → ${folderName}...`);
copyDirSync(starterDir, targetDir);

// ─── Step 2: Remove artifacts ───────────────────────────────────────────────

console.log('  🧹 Removing build artifacts...');
for (const dir of ['bin', 'obj', '.git', 'nohup.out', '.vscode', '.DS_Store']) {
  const p = path.join(targetDir, dir);
  if (fs.existsSync(p)) {
    fs.rmSync(p, { recursive: true, force: true });
    console.log(`     🗑️  Removed ${dir}`);
  }
}

// Remove clone.js from the new project
const clonePath = path.join(targetDir, 'clone.js');
if (fs.existsSync(clonePath)) {
  fs.unlinkSync(clonePath);
  console.log('     🗑️  Removed clone.js');
}

// ─── Step 3: Rename project & source files ──────────────────────────────────

console.log('  📝 Renaming project files...');

const oldCsproj = path.join(targetDir, 'starter.mcp.csproj');
const newCsproj = path.join(targetDir, csprojName);
if (fs.existsSync(oldCsproj)) {
  fs.renameSync(oldCsproj, newCsproj);
  console.log(`     ✅ starter.mcp.csproj → ${csprojName}`);
}

const oldTool = path.join(targetDir, 'Tools', 'StarterTool.cs');
const newTool = path.join(targetDir, 'Tools', `${toolClassName}.cs`);
if (fs.existsSync(oldTool)) {
  fs.renameSync(oldTool, newTool);
  console.log(`     ✅ StarterTool.cs → ${toolClassName}.cs`);
}

const oldPrompt = path.join(targetDir, 'Prompts', 'StarterPrompts.cs');
const newPrompt = path.join(targetDir, 'Prompts', `${promptClassName}.cs`);
if (fs.existsSync(oldPrompt)) {
  fs.renameSync(oldPrompt, newPrompt);
  console.log(`     ✅ StarterPrompts.cs → ${promptClassName}.cs`);
}

// ─── Step 4: Replace content in text files ──────────────────────────────────

console.log('  🔄 Replacing content in code and configuration files...');

const TEXT_EXTENSIONS = new Set([
  '.cs', '.csproj', '.sln', '.json', '.xml', '.yaml', '.yml',
  '.dockerfile', '.md', '.sh', '.txt', '.env'
]);

function replaceInFile(filePath) {
  const ext = path.extname(filePath).toLowerCase();
  if (!TEXT_EXTENSIONS.has(ext) && path.basename(filePath) !== 'Dockerfile') return;

  let content = fs.readFileSync(filePath, 'utf8');
  const original = content;

  // Order matters — more specific first
  content = content
    .replaceAll('starter.mcp.dll',    dllName)
    .replaceAll('starter.mcp.csproj', csprojName)
    .replaceAll('starter.mcp',        folderName)
    .replaceAll('starter_mcp',        namespace)
    .replaceAll('StarterTool',        toolClassName)
    .replaceAll('StarterPrompts',     promptClassName)
    .replaceAll('Starter MCP Server', displayName)
    .replaceAll('Starter MCP',        `${pascalName} MCP`)
    .replaceAll('starter mcp',        `${name} mcp`)
    .replaceAll('DOMAIN STARTER',     `DOMAIN ${pascalName.toUpperCase()}`)
    .replaceAll('Domain Starter',     `Domain ${pascalName}`)
    .replaceAll('domain Starter',     `domain ${pascalName}`)
    .replaceAll('Starter Database',   `${pascalName} Database`)
    .replaceAll('STARTER MODE',       `${pascalName.toUpperCase()} MODE`)
    .replaceAll('starter-mcp',        serverName)
    .replaceAll('apbn-starter-mcp',   `apbn-${name}-mcp`)
    .replaceAll('- \\"starter\\":',   `- \\"${name}\\":`)
    .replaceAll('"starter"',          `"${name}"`)
    .replaceAll('5170',               String(port))
    .replaceAll('5160',               String(port))
    .replaceAll('/ABSOLUTE/PATH/TO/starter.mcp', targetDir);

  if (content !== original) {
    fs.writeFileSync(filePath, content);
  }
}

function walkAndReplace(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const fullPath = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walkAndReplace(fullPath);
    } else {
      replaceInFile(fullPath);
    }
  }
}

walkAndReplace(targetDir);
console.log('     ✅ All references updated');

// ─── Done ───────────────────────────────────────────────────────────────────

console.log(`
  ─────────────────────────────────────────────────────
  ✅ Done! Created: ../${folderName}/

  Next steps:
    1. Build project:
         cd ../${folderName}
         dotnet build

    2. Run MCP Server (Mode HTTP/SSE untuk Satu APBN Assistant API):
         dotnet run --http
         # → Running on http://localhost:${port}/mcp
         # → Health check: http://localhost:${port}/healthz

    3. Credentials & Settings (Development):
         File 'appsettings.Development.json' telah disiapkan dengan ApiKey default.
         File ini sudah ada di .gitignore (aman dari commit git).
         Letakkan connection string sensitif atau secret API di file tersebut.

    4. Register to Satu APBN Assistant API:
         Opsi A - Via IAM Database (Production/Staging):
           Daftarkan server '${name}' pada master MCP IAM dengan endpoint:
           http://localhost:${port}/mcp

         Opsi B - Via assistant.api (appsettings.Development.json):
           "Mcp": {
             "Servers": {
               "${name}": "http://localhost:${port}"
             }
           }

    5. Add Database or Vector Store (lihat README.md untuk resep lengkap):
         - SQL Server: dotnet add package Microsoft.EntityFrameworkCore.SqlServer
         - PostgreSQL: dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL
         - pgvector:   dotnet add package Pgvector.EntityFrameworkCore
  ─────────────────────────────────────────────────────
`);
