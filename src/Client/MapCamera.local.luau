--!strict
-- Keeps the camera out of the cliffs, the ground and the lighthouse of the Beacon Falls map.
-- Roblox's own camera only stops at parts that are both visible and solid. On this map the meshes are visible and the hitboxes are solid.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig")).MapMotion.Camera
local map = Workspace:WaitForChild("Map"):WaitForChild("BeaconFalls", math.huge) :: Model

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { map:WaitForChild("Island"):WaitForChild("Hitboxes"), map:WaitForChild("Lighthouse"):WaitForChild("Hitboxes") }

local pulled = 0 -- how far the camera is pulled in, in studs

RunService:BindToRenderStep("MapCamera", Enum.RenderPriority.Camera.Value + 1, function(delta)
	local camera = Workspace.CurrentCamera
	if not camera or camera.CameraType ~= Enum.CameraType.Custom then
		pulled = 0
		return
	end
	local focus = camera.Focus.Position
	local back = camera.CFrame.Position - focus
	local distance = back.Magnitude
	if distance < 1 then
		pulled = 0
		return
	end
	local hit = Workspace:Spherecast(focus, config.Radius, back, params)
	local needed = if hit then distance - hit.Distance else 0
	-- In at once, so it never shows the inside of a rock. Out softly.
	pulled = if needed > pulled then needed else needed + (pulled - needed) * math.exp(-config.EaseOut * delta)
	if pulled > 0.01 then
		camera.CFrame -= back.Unit * math.min(pulled, distance - 0.5)
	end
end)
