<p align="center">
  <img src="./thumbnail.png" alt="FiveM DevKit" width="768" />
</p>

<h1 align="center">✦ FiveM DevKit ✦</h1>

<p align="center">
  <b>Supercharge your FiveM development with AI assistance</b><br/>
  <sub>A CLI toolkit to manage, share, and sync AI IDE configurations for FiveM</sub>
</p>

<p align="center">
  <a style="text-decoration: none;" href="https://www.npmjs.com/package/fivem-devkit-cli" target="_blank">
    <img src="https://img.shields.io/npm/v/fivem-devkit-cli?style=flat-square&color=000000" alt="npm version" />
  </a>
  <a style="text-decoration: none;" href="https://www.npmjs.com/package/fivem-devkit-cli" target="_blank">
    <img src="https://img.shields.io/npm/dm/fivem-devkit-cli?style=flat-square&color=000000" alt="npm downloads" />
  </a>
  <!-- <img src="https://img.shields.io/github/license/duongductrong/cursor-kit?style=flat-square&color=0047E1" alt="license" /> -->
</p>

## 🚀 Quick Start

```bash
# Install globally
npm install -g fivem-devkit-cli

# Or use directly with npx
npx fivem-devkit-cli init
```

**CLI Aliases:** `fivem-devkit`, `fivem-dk`, or `fdk`

```bash
# All of these work
fivem-devkit init
fivem-dk init
fdk init
## ✨ Features

- **🎮 FiveM Specialized** - Built-in knowledge for NUI development (React, Vue, jQuery, Vanilla).
- **📜 Commands** - Reusable prompt templates for `/fix`, `/explain`, `/implement`, etc.
- **📋 Rules** - Project-specific AI behavior guidelines for coding styles and Git.
- **🎓 Skills** - Comprehensive guides for FiveM NUI, Frontend, Backend, and Design.
- **📏 Unit Conversion** - Automatic PX to VH/VW conversion rules.
- **🎨 Figma Fidelity** - Strict adherence to designs when using Figma MCP.
- **🔄 Sync** - Keep configurations updated from the community.
- **🔗 Share** - Share configs over LAN or Internet.

## 📦 Commands

### `init`

Initialize rules, and skills in your project. This is how you "install" the DevKit guidelines into your server resources.

```bash
fdk init                                   # Interactive selection (pick one or more IDEs)
fdk init -t cursor                         # Quick init for Cursor IDE (.cursor/)
fdk init -t dual -a                        # Claude Code + AntiGravity side by side, all templates
fdk init -t claude-code,google-antigravity # Same as dual, explicit list
fdk init --skills                          # Only install specific skills (like FiveM NUI)
```

**Target options** (comma-separated for several at once):
- `cursor` - Creates `.cursor/` directory structure for Cursor IDE
- `github-copilot` - Creates `.github/copilot-instructions.md` and related structure for GitHub Copilot
- `google-antigravity` - Creates `.agents/` directory with rules, workflows, and skills for Google AntiGravity
- `claude-code` - Creates `.claude/` (commands, rules, skills) and a managed block in `CLAUDE.md`
- `dual` - Shortcut for `claude-code,google-antigravity`

The chosen targets are saved in `.fivemdevkit`, so `pull`, `add`, `remove` and `list` work on all of them without `-t`.

**Per-target profiles:** `templates/manifest.json` can exclude templates per IDE under `profiles`. Claude Code uses a lean profile: generic commands (`/fix`, `/explain`, `/refactor`, `/test`, `/docs`, `/implement`, `/readme`, `/senior-review`), the `toc` rule and the generic skills (`backend-development`, `ui-styling`, `problem-solving`, `research`, `sequential-thinking`) are left out, since Claude handles those natively and loads rules/skills on its own. It keeps the FiveM rules and skills, personal conventions, the Second Brain, `/brain` and `/handoff`. Pass `--full` to `init` or `pull` to install everything anyway.

#### Dual mode (Claude Code + AntiGravity at the same time)

With both targets, every command, rule and skill exists in both IDEs, generated from the same templates. The `multi-agent` rule and the `AGENT_BOARD.md` file let two chats edit the same workspace without stepping on each other:

- Before editing, each agent registers its task and files under **In Progress** on `AGENT_BOARD.md`, and does not touch files the other agent registered.
- No `git checkout/restore/reset/stash/clean`, and no formatting the whole repo: the other agent's work is not committed yet.
- `/handoff` closes the task and leaves a short note for the other chat. Durable knowledge still goes to the Second Brain (`/brain`), which both agents share.
- Fill in **Roles** on the board to split areas (e.g. AntiGravity on NUI, Claude on Lua/server).

Tip: add `AGENT_BOARD.md` to `.gitignore` if you don't want the board in version control.

### `add`

Interactively create a new command, rule, or skill with a starter template. Supports targeting different AI IDEs.

```bash
cursor-kit add                              # Interactive mode (prompts for target)
cursor-kit add --target cursor              # Add to Cursor IDE
cursor-kit add --target github-copilot      # Add to GitHub Copilot
cursor-kit add --target google-antigravity  # Add to Google AntiGravity
cursor-kit add -t command                   # Add a command
cursor-kit add -t rule                      # Add a rule
cursor-kit add -t skill                     # Add a skill
cursor-kit add -t command -n my-command     # Quick create
cursor-kit add --target cursor -t rule -n my-rule  # Full example
```

### `pull`

Fetch the latest updates from the cursor-kit repository. Supports targeting different AI IDEs.

```bash
cursor-kit pull                         # Interactive mode (prompts for target)
cursor-kit pull -t cursor               # Pull to Cursor IDE
cursor-kit pull -t github-copilot       # Pull to GitHub Copilot
cursor-kit pull -t google-antigravity   # Pull to Google AntiGravity
cursor-kit pull -c                      # Only pull commands
cursor-kit pull -r                      # Only pull rules
cursor-kit pull -s                      # Only pull skills
cursor-kit pull -f                      # Force overwrite without confirmation
cursor-kit pull -t cursor -r -f         # Pull rules to Cursor with force
```

### `list`

Display all available commands, rules, and skills in your project.

```bash
cursor-kit list           # List everything
cursor-kit list -c        # Only list commands
cursor-kit list -r        # Only list rules
cursor-kit list -s        # Only list skills
cursor-kit list -v        # Verbose mode with file paths
```

### `remove`

Remove a command, rule, or skill from your project. Supports targeting different AI IDEs.

```bash
cursor-kit remove                        # Interactive mode (prompts for target)
cursor-kit remove --target cursor        # Remove from Cursor IDE
cursor-kit remove --target github-copilot       # Remove from GitHub Copilot
cursor-kit remove --target google-antigravity   # Remove from Google AntiGravity
cursor-kit remove -t command -n my-command      # Quick remove
cursor-kit remove -f                     # Skip confirmation
cursor-kit remove --target cursor -t rule -n my-rule -f  # Full example
```

### `brain`

Manage the Second Brain: an Obsidian vault (`brain-<folder-name>/`) shared by you and every AI agent as long-term project memory.

```bash
fdk brain init    # Create the vault, or add missing standard files (never overwrites notes)
fdk brain index   # Rebuild INDEX.md from the frontmatter of every note
fdk brain check   # Report notes without frontmatter, stale `files:` paths and broken wikilinks
```

`fdk init` creates the vault automatically when the `second-brain` rule is installed, and the rule is rendered with the real vault path. Agents find notes through `INDEX.md` or by grepping the file names listed in each note's `files:` frontmatter. They record bugs, gotchas and concepts on their own, and ask before recording decisions or your preferences. Vault layout: `project/` (`overview`, `stack`, `conventions`), `decisions/`, `bugs/`, `gotchas/`, `concepts/` and `_templates/`.

### `share`

Share AI IDE configs over LAN or Internet via HTTP. Perfect for transferring your configuration to another machine.

```bash
cursor-kit share                    # Interactive mode (choose LAN or Internet)
cursor-kit share -p 9000            # Use a specific port
cursor-kit share -n lan             # Share over local network only
cursor-kit share -n internet        # Share via public tunnel URL
cursor-kit share -n internet -t localtunnel   # Use localtunnel (default, free)
cursor-kit share -n internet -t ngrok         # Use ngrok (more reliable)
```

**Network modes:**

| Mode | Description | Use Case |
|------|-------------|----------|
| `lan` | Local network only | Same WiFi/network, faster |
| `internet` | Public tunnel URL | Different networks, anywhere |

**Tunnel providers:**

| Provider | Pros | Setup |
|----------|------|-------|
| `localtunnel` | Free, no account required | Works out of the box |
| `ngrok` | More reliable, stable URLs | Requires [free account](https://dashboard.ngrok.com) |

**How it works:**

- Detects available configs (`.cursor`, `.agents`, `.github`) in current directory
- Starts an HTTP server (LAN) or creates a public tunnel (Internet)
- Displays the `receive` command to run on the target machine
- Automatically shuts down after successful transfer

### `receive`

Receive and extract shared AI IDE configs from a `cursor-kit share` URL.

```bash
cursor-kit receive http://192.168.1.15:8080     # Receive from LAN URL
cursor-kit receive https://abc123.loca.lt       # Receive from tunnel URL
cursor-kit receive https://abc123.ngrok.io      # Receive from ngrok URL
cursor-kit receive <url> -f                     # Force overwrite without prompts
```

**Conflict handling:**

When existing configs are detected, you can choose to:
- **Overwrite** - Replace all conflicting files
- **Merge** - Keep existing files, add new ones only
- **Cancel** - Abort the operation

**Example workflow (LAN):**

```bash
# On source machine (has the configs)
cd ~/project-with-configs
cursor-kit share -n lan
# Output: cursor-kit receive http://192.168.1.15:8080

# On target machine (same network)
cd ~/new-project
cursor-kit receive http://192.168.1.15:8080
```

**Example workflow (Internet):**

```bash
# On source machine (has the configs)
cd ~/project-with-configs
cursor-kit share -n internet
# Output: cursor-kit receive https://abc123.loca.lt

# On target machine (anywhere in the world)
cd ~/new-project
cursor-kit receive https://abc123.loca.lt
```

### `instance`

Manage multiple Cursor IDE instances for multi-account login. **macOS only.**

This command allows you to create separate Cursor instances, each with its own identity (bundle ID) and data directory. Perfect for users who need to work with multiple Cursor accounts simultaneously.

```bash
cursor-kit instance                                  # Interactive mode
cursor-kit instance -l                               # List existing instances
cursor-kit instance -a create -n "Cursor Work"       # Create instance
cursor-kit instance -a alias -n "Cursor Work"        # Add/update alias for instance
cursor-kit instance -a reinstall -n "Cursor Work"    # Reinstall instance (fix after updates)
cursor-kit instance -a remove -n "Cursor Work"       # Remove instance
```

**How it works:**

- Creates a copy of Cursor.app in `~/Applications/`
- Assigns a unique bundle identifier (e.g., `com.cursor.cursorwork`)
- Creates a separate data directory in `~/Library/Application Support/`
- Re-signs the app with an ad-hoc signature
- Each instance can be logged into with a different Cursor account
- Reinstall refreshes the instance with the latest Cursor version while preserving your data

**Shell Aliases:**

When creating an instance, you can set up a shell alias to quickly open directories in that instance (similar to the `cursor` command):

```bash
# Create instance with interactive alias setup
cursor-kit instance -a create -n "Cursor Work"
# You'll be prompted: "Would you like to create a shell alias?"

# Create instance with alias in one command
cursor-kit instance -a create -n "Cursor Work" -A cursor-work

# Specify alias storage location
cursor-kit instance -a create -n "Cursor Work" -A cursor-work --aliasLocation shell-config
cursor-kit instance -a create -n "Cursor Work" -A cursor-work --aliasLocation home-bin
cursor-kit instance -a create -n "Cursor Work" -A cursor-work --aliasLocation usr-local-bin

# Skip alias creation prompt
cursor-kit instance -a create -n "Cursor Work" --skipAlias
```

**Managing aliases for existing instances:**

Use the `alias` action to add, update, or remove aliases for instances that already exist:

```bash
# Interactive alias management
cursor-kit instance -a alias
# Select an instance, then choose to add/update/remove alias

# Add or update alias for a specific instance
cursor-kit instance -a alias -n "Cursor Work"

# Directly specify the alias name
cursor-kit instance -a alias -n "Cursor Work" -A cursor-work

# Specify alias name and storage location
cursor-kit instance -a alias -n "Cursor Work" -A cursor-work --aliasLocation home-bin
```

**Alias storage locations:**

| Location | Path | Description |
|----------|------|-------------|
| `shell-config` | `~/.zshrc` or `~/.bashrc` | Adds a shell function (restart terminal or `source` to activate) |
| `home-bin` | `~/bin/` | Creates an executable script (add `~/bin` to PATH if needed) |
| `usr-local-bin` | `/usr/local/bin/` | Creates a system-wide executable (may require sudo) |

**Using aliases:**

After creating an alias, you can open directories in your Cursor instance:

```bash
# Open current directory
cursor-work .

# Open a specific project
cursor-work ~/projects/my-app

# The alias works just like the original 'cursor' command
```

**Example workflow:**

```bash
# Create an instance for work projects with alias
cursor-kit instance -a create -n "Cursor Enterprise"
# When prompted, set alias to "cursor-work"

# Create another for personal use
cursor-kit instance -a create -n "Cursor Personal" -A cursor-personal

# List all your instances (shows associated aliases)
cursor-kit instance --list
# Output:
# ● Cursor Enterprise (alias: cursor-work)
#   └─ ~/Applications/Cursor Enterprise.app
# ● Cursor Personal (alias: cursor-personal)
#   └─ ~/Applications/Cursor Personal.app

# Use the aliases to open projects
cursor-work ~/work/project-a
cursor-personal ~/personal/side-project

# Add alias to an instance that doesn't have one
cursor-kit instance -a alias -n "Cursor Enterprise" -A cursor-enterprise

# Update an existing alias (change name or storage location)
cursor-kit instance -a alias -n "Cursor Enterprise"
# Select "Update alias" to change the alias name

# Fix an instance after Cursor update (preserves your data and alias)
cursor-kit instance -a reinstall -n "Cursor Enterprise"

# Remove an instance (will prompt to remove associated alias)
cursor-kit instance -a remove -n "Cursor Personal"
```

## 📁 Directory Structure

After running `cursor-kit init`, your project will have different structures depending on the target:

### Cursor IDE (default)

```
your-project/
└── .cursor/
    ├── commands/              # Prompt templates (.md)
    │   ├── docs.md
    │   ├── explain.md
    │   ├── fix.md
    │   ├── implement.md
    │   ├── refactor.md
    │   ├── senior-review.md
    │   └── test.md
    ├── rules/                 # AI behavior rules (.mdc)
    │   ├── coding-style.mdc
    │   ├── git.mdc
    │   └── toc.mdc
    └── skills/                # Comprehensive guides with references
        ├── backend-development/
        │   ├── SKILL.mdc
        │   └── references/
        ├── frontend-design/
        │   ├── SKILL.mdc
        │   └── references/
        ├── problem-solving/
        │   ├── SKILL.mdc
        │   └── references/
        ├── research/
        │   └── SKILL.mdc
        ├── sequential-thinking/
        │   ├── SKILL.mdc
        │   ├── references/
        │   └── scripts/
        └── ui-styling/
            ├── SKILL.mdc
            └── references/
```

### GitHub Copilot

```
your-project/
└── .github/
    ├── copilot-instructions.md    # Main instructions file
    └── copilot-instructions/      # Organized instructions
        ├── commands/              # Prompt templates (.md)
        │   ├── docs.md
        │   ├── explain.md
        │   ├── fix.md
        │   ├── implement.md
        │   ├── refactor.md
        │   ├── senior-review.md
        │   └── test.md
        ├── rules/                 # AI behavior rules (.md)
        │   ├── coding-style.md
        │   ├── git.md
        │   └── toc.md
        └── skills/                # Comprehensive guides with references
            ├── backend-development/
            │   ├── SKILL.md
            │   └── references/
            └── ... (other skills)
```

### Google AntiGravity

```
your-project/
└── .agents/
    ├── workflows/                 # Workflow templates (.md)
    │   ├── docs.md
    │   ├── explain.md
    │   ├── fix.md
    │   ├── implement.md
    │   ├── refactor.md
    │   ├── senior-review.md
    │   └── test.md
    ├── rules/                     # AI behavior rules (.md)
    │   ├── coding-style.md
    │   ├── git.md
    │   └── toc.md
    └── skills/                    # Comprehensive guides with references
        ├── backend-development/
        │   ├── SKILL.md
        │   └── references/
        └── ... (other skills)
```

### Claude Code

```
your-project/
├── CLAUDE.md                      # Managed block: commands, second brain, @GEMINI.md import
└── .claude/
    ├── commands/                  # Slash commands (/fix, /brain, /handoff...) with $ARGUMENTS
    ├── rules/                     # Loaded automatically; NUI styling and FiveM security
    │                              # are scoped with `paths:` to matching files
    └── skills/                    # Same skills, `name` normalized to the directory slug
```

## 🎯 Included Templates

### Commands

| Command     | Description                                    |
| ----------- | ---------------------------------------------- |
| `docs`      | Create or update documentation                 |
| `explain`   | Clear technical explanations                   |
| `fix`       | Diagnose and fix bugs with root cause analysis |
| `brain`     | Record bugs, decisions and gotchas in the Second Brain |
| `handoff`   | Leave a handoff on `AGENT_BOARD.md` for the other agent (dual mode) |
| `readme`    | Generate the project README from the real codebase |
| `implement` | Convert feature ideas into actionable plans    |
| `refactor`  | Improve code quality without changing behavior |
| `senior-review` | Comprehensive code review checklist      |
| `test`      | Generate comprehensive test suites             |

### Rules

| Rule           | Description                                |
| -------------- | ------------------------------------------ |
| `coding-style` | Core coding conventions and best practices |
| `git`          | Commit and branching conventions           |
| `multi-agent`  | Coordination protocol for Claude Code + AntiGravity in the same workspace |
| `toc`          | Table of contents for rule selection      |

### Skills

| Skill                  | Description                                                                        |
| ---------------------- | ---------------------------------------------------------------------------------- |
| `backend-development`  | API design, architecture, authentication, security, and DevOps patterns           |
| `frontend-design`      | Create distinctive, production-grade interfaces with bold aesthetics (avoid generic AI slop) |
| `problem-solving`      | Techniques for complexity spirals, innovation blocks, meta-patterns, and scale testing |
| `research`             | Systematic research methodology for technical solutions with report generation     |
| `sequential-thinking`  | Structured problem-solving with revision, branching, and hypothesis verification   |
| `ui-styling`           | shadcn/ui components, Tailwind CSS utilities, theming, accessibility, and canvas-based visual design |
| `nui-reverse-engineering` | Rebuild a FiveM NUI from its built/minified bundle (Vue or React) into an editable React project, with extraction scripts for code, icons and data |
| `nui-qa` | Verify a NUI (callbacks, screens, keys) with a fixed scope and time budget, prioritized by risk, instead of testing every button |
| `fivem-asset-pipeline` | Custom GTA V/FiveM assets with Blender + Sollumz + CodeWalker: ped clothing and backpacks (ready-to-run scripts), modeling from reference images, webbing straps threaded through real buckles and rings, static props, YDR/YBN/YTYP/YMAP/YTD and MLO |
| `fivem-custom-animation` | Custom GTA V/FiveM animations (`.ycd`) posed by code in Blender and written in the format of the original game animations: walk cycles, idles, transitions, upper-body carry, with conversion and round-trip scripts |
| `discord-changelog` | Short pt-BR changelog for Discord, one line per change with a type tag (NOVO, CORREÇÃO, AJUSTE...), copied to the clipboard |

## 🛠️ Development

```bash
# Clone the repo
git clone https://github.com/duongductrong/cursor-kit.git
cd cursor-kit

# Install dependencies
pnpm install

# Build
pnpm build

# Run locally
node dist/cli.js

# Development mode (watch)
pnpm dev
```

### Requirements

- Node.js >= 18.0.0

## 📄 License

MIT © [duongductrong](https://github.com/duongductrong)

---

<p align="center">
  Made with ♥ for the Cursor community
</p>
