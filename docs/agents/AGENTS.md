# Fish For Sea Monsters

A Roblox game. These are the working guidelines for anyone, human or agent, working in this repository.

## Git

- Commit and push often, in small steps.
- Work directly on `main`. Do not create separate branches.

## Layout

- `src/`: game source
- `docs/agents/`: all project documentation, including these guidelines
- `docs/concept_art/`: concept art, screenshots and other visual references

## Documentation

- Put all documentation in `docs/agents/`.
- The root `CLAUDE.md` only points here. Do not put guidelines in it.

## Concept art and Git LFS

- Everything in `docs/concept_art/`, including subfolders, is stored in Git LFS. The exceptions are Markdown files and `.gitkeep`, which stay in regular git. The rules are in `.gitattributes`.
- Git LFS must be installed. Run `git lfs install` once per computer.
- Add art with a normal `git add`. Use `git lfs ls-files` to check that it went to LFS.
- Put images in this folder, because images elsewhere in the repository are not tracked by LFS.
- Link to art from docs with relative paths. For example, from a file in `docs/agents/`: `![Kraken](../concept_art/kraken.png)`.
