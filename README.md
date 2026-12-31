# AdaEngine Agent Plugins

Install the Ada skills in Codex, Claude Code, or another client that supports Agent Skills.

| Plugin | Use it for | Try asking |
| --- | --- | --- |
| [Ada Studio](plugins/ada-studio/skills/) | Making games and writing Studio plugins. Covers AdaScript, panels, desktop system APIs and native extensions. | “Open my Ada project and help me build a playable 3D scene.” |
| [AdaEngine Development](plugins/adaengine-development/skills/) | Contributing to the AdaEngine repository. Covers Swift, ECS, rendering, editor UI, Spec Kit, testing, and review. | “Find where AdaEngine dispatches ECS systems and explain how to test a change.” |

Ada Studio skills that operate on the editor need a running Studio instance and a configured
MCP client. For Codex, run `adastudio mcp configure codex`. For Claude Code, use
`adastudio mcp configure claude`. See the [Ada Studio CLI guide](https://github.com/AdaEngine/Ada/blob/main/Editor/Documentation/CLI.md#terminal-agent-setup-and-offline-references).
Use either the Studio CLI's bundled skill installation or the plugin for a given client to avoid
duplicate entries.

Contributor skills expect a checkout of [AdaEngine](https://github.com/AdaEngine/Ada) as the
working directory. Its `AGENTS.md`, `.agents/knowledge/`, `.specify/`, and validation scripts
describe the workflow for that checkout.

## Write a plugin

Choose a skill based on what the plugin needs to do.

| Skill | Try asking |
| --- | --- |
| [ada-plugin-authoring](plugins/ada-studio/skills/ada-plugin-authoring/SKILL.md) | Should my import tool run as an engine plugin, a Studio service or a panel? |
| [ada-studio-panels](plugins/ada-studio/skills/ada-studio-panels/SKILL.md) | Create a panel that edits the selected entity with Undo support. |
| [ada-studio-system-plugins](plugins/ada-studio/skills/ada-studio-system-plugins/SKILL.md) | Query a local language model from AdaScript and save the answer in a folder I select. |
| [ada-studio-native-extensions](plugins/ada-studio/skills/ada-studio-native-extensions/SKILL.md) | Package a C++ adapter, edit a buffer through a bounded view and release it. |

Desktop system plugins require Studio tool API 5. Signed native extensions require protocol 5
on Windows x64 or Linux x64. Installing a skill grants no file, network or process access.
The user reviews those requests separately in the Studio project.

## Codex

```sh
codex plugin marketplace add AdaEngine/AdaAgentPlugin
codex plugin add ada-studio@ada-agent-plugin
codex plugin add adaengine-development@ada-agent-plugin
```

Install the plugin you need and start a new session in your project. The registered marketplace
also appears in the desktop app's plugin browser.

## Claude Code

```sh
claude plugin marketplace add AdaEngine/AdaAgentPlugin
claude plugin install ada-studio@ada-agent-plugin
claude plugin install adaengine-development@ada-agent-plugin
```

Start a new session in your project. To select a skill explicitly, use its namespaced command,
such as `/ada-studio:ada-project-orientation` or `/adaengine-development:adaengine-development`.
When the AdaEngine guide names a Spec Kit skill like `$speckit-specify`, use
`/adaengine-development:speckit-specify` in Claude Code.

## Other Agent Skills clients

Run these commands from the Ada project where you want to install the skills.

```sh
npx skills add AdaEngine/AdaAgentPlugin --list
npx skills add AdaEngine/AdaAgentPlugin --skill ada-project-orientation
```

Install related skills together when following a multi-skill workflow.

## Maintaining the packages

Edit the Ada-authored skills under `plugins/*/skills/` here. Update a skill and its supporting
files together. Spec Kit generates `speckit-*` from the Ada repository's pinned integration and
preset. Bring regenerated copies here when updating that integration.

To test local changes before publishing, run the marketplace add command from this checkout
with `.` for Codex or `./` for Claude Code as the source.

For changes that ship with AdaEngine or Ada Studio, refresh the bundled copies in your checkout
and include the resulting changes in Ada's next update. Studio packages these copies for offline
use, and Codex discovers the contributor bundle in a fresh Ada checkout:

```sh
python tools/sync_skills.py ../AdaEngine --write
python tools/sync_skills.py ../AdaEngine
```

If a skill file was removed, review and remove its bundled counterpart in Ada. The sync tool
reports extra tracked files and protects local edits. When distributing new plugin releases,
bump the versions in the matching manifests together.

The packages are distributed under [MIT](LICENSE). See the included
[Spec Kit license](plugins/adaengine-development/SpecKit-LICENSE),
[Studio UI/UX provenance](plugins/adaengine-development/skills/ui-ux-pro-max/references/provenance.md),
and [pixel-art notice](plugins/ada-studio/skills/ada-pixel-art/NOTICE.md) for bundled material.
