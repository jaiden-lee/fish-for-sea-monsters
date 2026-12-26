--!strict
-- Plays the background music, one song after the other, and turns it down while fishing.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sounds = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Sounds"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local player = Players.LocalPlayer

local function refreshVolume()
	-- Training is InScene too, but players do it for a long time.
	local isFishing = player:GetAttribute("InScene") == true and player:GetAttribute("IsTraining") ~= true
	Sfx.fadeMusic(if isFishing then Sounds.Music.SceneVolume else 1)
end
player:GetAttributeChangedSignal("InScene"):Connect(refreshVolume)
player:GetAttributeChangedSignal("IsTraining"):Connect(refreshVolume)
refreshVolume()

while true do
	for _, song in Sounds.Music.Tracks do
		if not Sfx.playSong(song) then
			warn(`Song {song.Id} didn't load`)
			task.wait(5)
		end
	end
end
