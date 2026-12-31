# Fish for Sea Monsters

A Roblox collection game. Players fish down into a giant hole in the ocean, use their best catch as bait, and keep their monsters in a pen that earns money.

These are the working guidelines for anyone, human or agent, working in this repository. The full design is in the file below. Read it before changing gameplay.

@GAME_DESIGN.md

Colors, menus, sea creatures, 3D models and map style are in the file below. Read it before making anything a player can see.

@STYLE_GUIDE.md

## How to treat the design

- The gameplay loop is final, which is the five steps under "Core loop". Ask before changing it.
- The regions, which fish are in each region, and all numbers are placeholders. Use them to build and test, but make them easy to replace.
- Items under "Decided" are agreed by the team, though some are only "sort of finalized" and say so. Ask before changing them.
- Items marked "Proposed" can be tuned.
- When a decision changes, update `docs/agents/GAME_DESIGN.md` in the same commit as the code.
- If something isn't in the design, ask instead of inventing a feature.

## How to work

- Keep every piece of work small, scoped and incremental. Build one thing, test it, then start the next.
- Don't build ahead of the current step. If a task is too big for one small change, split it and propose the first part.
- Before any work on a cutscene, effect, model, animation, map or menu, read every skill that fits it in `.claude/skills/`, often more than one. That keeps the style the same everywhere (asked for by Kai). Write new style rules back into the skill.

## Concept art

Before building anything a player can see, open the matching image. Paths are from the top of this repo.

**Don't copy the art style of these images.** Use them for what things are, where they go and what a screen contains. The real style is in `docs/agents/STYLE_GUIDE.md`. Ask before making final art for anything it marks as proposed or still to decide.

| Working on | Open |
| --- | --- |
| Overall mood, not the art style | `docs/concept_art/key-art.jpg` |
| Map positions and sizes | `docs/concept_art/map/layout-a.jpg` |
| Map look in 3D | `docs/concept_art/map/birds-eye.jpg` |
| Cast spot, training crane, waterfalls, bridges | `docs/concept_art/map/cast-and-training-spot.jpg` |
| Beacon Falls map: view from the spawn, from above, and measurements | `docs/concept_art/map/beacon-falls/spawn-view.png`, `aerial.png` and `blueprint.png` |
| Fishing layers under the hole | `docs/concept_art/map/fishing-layers/all-layers.jpg`, `stack.png`, or one layer, such as `4-midnight-zone.jpg` |
| Training spot | `docs/concept_art/training/anchor-stations.png` for the 20 stations, `black-hole-1-down.png` and `black-hole-2-up.png` in the same folder for the hole |
| Rod shop building (the same building in red) | `docs/concept_art/map/bait-shop-building.jpg` |
| Fishing rods, three per sheet in shop order | `docs/concept_art/rods/Rods-01-03.png` to `Rods-13-15.png` |
| Main fishing screen | `docs/concept_art/screens/fishing.jpg` |
| Monster pens | `docs/concept_art/pens/monster-pen.jpg` |
| One region under the hole | Its fishing layer above. `docs/concept_art/regions/` shows the old six regions, which are out of the game |
| One sea creature | Its sheet, linked under "Creature sheets" in `docs/agents/GAME_DESIGN.md`, such as `docs/concept_art/fish/01-Coral-Reef-0m/01-03.png` |
| All sea creatures, as a list | `docs/concept_art/fish/Creature-index.csv` |

- Open only what the task needs, not the whole folder.
- The design doc wins over images for numbers and rules. For which creature a fish is and its colors, its own sheet wins over other pictures.
- The images are in Git LFS. If one opens as a few lines of text starting with `version https://git-lfs.github.com`, it hasn't been downloaded. Run `git lfs pull` and open it again. Don't guess what it shows.
- When you add a fish, add its image to `docs/concept_art/fish/` if it isn't there yet, and link it in the fish table in `docs/agents/GAME_DESIGN.md`.

### Adding images with Git LFS

- Everything in `docs/concept_art/`, including subfolders, is stored in Git LFS. The exceptions are Markdown files and `.gitkeep`, which stay in regular git. The rules are in `.gitattributes`.
- Add art with a normal `git add`. Use `git lfs ls-files` to check that it went to LFS.
- Put images in this folder, because images elsewhere in the repository are not tracked by LFS.
- Link to art from docs with relative paths. For example, from a file in `docs/agents/`: `![Pip, Button and Peach Snap](../concept_art/fish/01-Coral-Reef-0m/01-03.png)`.

## Where things live

| What | Where |
| --- | --- |
| Scripts | `src/`, synced to Studio with Script Sync |
| Map, models, lighting, GUI objects | The shared place in Roblox Studio (Team Create) |
| Design decisions | `docs/agents/GAME_DESIGN.md` |
| Style rules | `docs/agents/STYLE_GUIDE.md` |
| Ideas for selling things for Robux | `docs/agents/MONETIZATION.md` |
| How to build a map | `.claude/skills/build-map/SKILL.md` |
| How to build a menu | `.claude/skills/roblox-ui/SKILL.md` |
| How to make a visual effect | `.claude/skills/vfx/SKILL.md` |
| How to make a cutscene or catch animation | `.claude/skills/cutscene/SKILL.md` |
| What to improve on the map in Studio | `docs/agents/MAP_NOTES.md` |
| Shared colors | `src/Shared/Palette.luau` |
| Every sound and its volume | `src/Shared/Sounds.luau` |
| Every visual effect | `src/Shared/Effects.luau`, played by `src/Client/Vfx.luau`. Its meshes are in `ReplicatedStorage.VfxMeshes`, and those with bones in `VfxRigs` |
| Animation, mesh, texture and grey texture ID of every new creature. Play the one in `AnimationId` | `docs/agents/creature-animations.csv` |
| All other documentation | `docs/agents/` |
| Concept art | `docs/concept_art/` (Git LFS) |

The root `CLAUDE.md` only points here. Do not put guidelines in it.

### Script folders

Each folder in `src/` syncs to a Folder of the same name in Studio, not to a whole service.

| In this repo | In Studio | What goes there |
| --- | --- | --- |
| `src/Server/` | `ServerScriptService.Server` | Game logic the server controls |
| `src/Shared/` | `ReplicatedStorage.Shared` | Shared modules, including all balance numbers |
| `src/Client/` | `StarterPlayer.StarterPlayerScripts.Client` | Input, camera, effects and the code that controls screens |

Build GUI objects directly in `StarterGui` through the Studio MCP. They are not synced to this repo. Don't put scripts in `StarterGui`: the scripts that control the screens go in `src/Client/`.

Keep the `HelloWorld` file in each folder, so the folder always exists in git.

### Script Sync file names

- `Name.server.luau` is a Script
- `Name.local.luau` is a LocalScript
- `Name.luau` is a ModuleScript

Script Sync only handles scripts and folders. Don't put attributes or tags on synced scripts, because they get skipped and work can be lost.

## Code rules

- The server decides everything that matters: catches, money, depth, unlocks and purchases. The client only asks and shows.
- Check every remote call on the server: right type, allowed, affordable and not too fast.
- Keep every balance number in one shared config module. No loose numbers in other scripts.
- Take colors from `src/Shared/Palette.luau`. No loose colors in other scripts. In Studio, use the same hex values.
- When a color or style rule changes, update `docs/agents/STYLE_GUIDE.md` in the same commit.
- Fish are data. Adding a fish should mean adding one entry and one model, with no new code.
- Test on a phone-sized screen. Buttons must be easy to tap.
- Use `--!strict` in new modules.

## Git and working together

Two people work on this, live in the same Roblox Studio place through Team Create. Keep version control simple.

- Work on `main` only. Don't create branches, worktrees or pull requests.
- Commit, pull and push often, in small steps.
- **Pull often:** before starting any piece of work, before every push, and now and then during long work. If a pull is blocked by uncommitted changes, commit your own first. Leave other people's and other chats' unfinished files alone.
- The live Studio place is the current version of the game. Git is the history and backup for scripts, docs and concept art.
- When a piece of work is done, commit it, then `git pull`, then `git push`. Commit first, because the other person's live edits may already be in your folder.
- **Studio wins.** When a script in Studio conflicts with the local file or with GitHub, keep the Studio version, then commit it. Read the live script through the Studio MCP to compare, and don't overwrite Studio changes with local ones.
- Being behind is not a conflict. If Studio only lacks a newer commit and nobody edited that script there, the newer commit should go into Studio. If you can't tell which it is, or can't reach Studio, ask.
- Never force push, and never throw away changes you didn't make. They may be the other person's.
- Commit before asking Claude for a big change, so it's easy to undo.
- Don't both edit the same script at the same time.
- Tell the other person before moving or deleting anything in the shared map.

## Setup for a new teammate

1. Install Roblox Studio, Git, Git LFS and Claude Code. Run `git lfs install` once.
2. Clone this repo and get edit access to the shared place. If the images didn't download, run `git lfs pull`.
3. In Studio, turn on Script Sync under File > Beta Features if you don't see it.
4. In Studio's Explorer, right-click each of the three Folders listed under [Script folders](#script-folders), choose Script Sync > Sync with Directory…, and pick the matching folder in `src/`. Sync the Folders, not the services they are in.
5. In Studio, open Assistant > ... > Settings > MCP Servers. Turn on "Enable Studio as MCP server", then turn on Claude Code under Quick connect.
6. Restart Claude Code and type `/mcp` to check that Studio is connected.
