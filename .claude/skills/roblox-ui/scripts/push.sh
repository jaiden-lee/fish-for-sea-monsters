#!/bin/bash
# Copies the kit, the menus and every client and shared script to src/Server/UiBuildTemp. Script Sync
# brings that folder to Studio, where install.luau uses it. Run "push.sh clean" when you're done.
cd "$(git rev-parse --show-toplevel)" || exit 1
temp=src/Server/UiBuildTemp
if [ "$1" = clean ]; then rm -rf "$temp"; exit; fi
here=.claude/skills/roblox-ui/scripts
mkdir -p "$temp/Menus" "$temp/Client" "$temp/Shared"
cp "$here"/UiKit.luau "$here"/install.luau "$temp"
cp "$here"/menus/*.luau "$temp/Menus"
for folder in Client Shared; do
	for file in $(git diff --name-only --diff-filter=AM HEAD -- "src/$folder"; git ls-files -o --exclude-standard "src/$folder"); do
		name=$(basename "$file" .luau)
		# Names lose their .local, so these copies are modules that never run by themselves.
		tr -d "\r" < "$file" > "$temp/$folder/${name//./__}.luau"
	done
done
ls -R "$temp"
