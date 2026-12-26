--!strict
-- Turns off Roblox's own walking, jumping and landing sounds, for every character.
-- Swimming, climbing and dying keep theirs.

local Players = game:GetService("Players")

local SILENT = { Running = true, Jumping = true, Landing = true, FreeFalling = true, GettingUp = true }

-- Roblox's script keeps changing the volume of some of these, so take the sound itself away.
local function silence(object: Instance)
	if not SILENT[object.Name] then
		return
	elseif object:IsA("Sound") then
		object.SoundId = ""
	elseif object:IsA("AudioPlayer") then
		object.Asset = ""
	end
end

local function watchCharacter(character: Model)
	character.DescendantAdded:Connect(silence)
	for _, object in character:GetDescendants() do
		silence(object)
	end
end

local function watchPlayer(player: Player)
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		watchCharacter(player.Character)
	end
end

Players.PlayerAdded:Connect(watchPlayer)
for _, player in Players:GetPlayers() do
	watchPlayer(player)
end
