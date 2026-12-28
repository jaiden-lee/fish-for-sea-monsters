--!strict
-- Teleports this player, for the buttons and messages that do that. TravelService moves them,
-- and says which places there are.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Travel
local player = Players.LocalPlayer
local travelRemote = ReplicatedStorage:WaitForChild("Travel") :: RemoteFunction

local Travel = {}

local isTravelling = false

-- Puts the camera behind the player, a little higher, looking the same way.
local function look(place: CFrame)
	local stop = os.clock() + settings.ArriveTime
	repeat
		RunService.RenderStepped:Wait()
		local character = player.Character
	until (character and (character:GetPivot().Position - place.Position).Magnitude < settings.ArriveDistance) or os.clock() > stop
	RunService.RenderStepped:Wait()
	local camera = Workspace.CurrentCamera
	if camera and camera.CameraType == Enum.CameraType.Custom then
		-- On phones Roblox's camera ignores a new CFrame unless it was off for a moment.
		camera.CameraType = Enum.CameraType.Scriptable
		local focus = camera.Focus.Position
		local direction = (place.LookVector - Vector3.yAxis * 0.3).Unit
		camera.CFrame = CFrame.lookAt(focus - direction * (camera.CFrame.Position - focus).Magnitude, focus)
		RunService.RenderStepped:Wait()
		camera.CameraType = Enum.CameraType.Custom
	end
end

-- button is the one that was pressed. It shakes when the player can't go there.
-- Returns true once they are there.
function Travel.go(button: any, name: string): boolean
	if isTravelling then
		return false
	end
	isTravelling = true
	local ok, place = pcall(function()
		return travelRemote:InvokeServer(name)
	end)
	isTravelling = false
	if not ok or not place then
		UiStyle.refuse(button)
		return false
	end
	Sfx.play("Travel")
	look(place)
	return true
end

-- Spawned, and moved to their own pond.
(ReplicatedStorage:WaitForChild("SentHome") :: RemoteEvent).OnClientEvent:Connect(look)

return Travel
