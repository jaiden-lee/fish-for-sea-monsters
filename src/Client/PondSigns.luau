--!strict
-- Draws the sign of every pond on the screen, right where it would float in the world.
-- That way fish, water and scenery can never hide it. The menus stay on top of it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local settings = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig")).Pond
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local PondSigns = {}

type Sign = { Frame: Frame, Position: Vector3, Size: Vector2, MaxDistance: number }

local player = Players.LocalPlayer
local signs: { Sign } = {}

local gui = Instance.new("ScreenGui")
gui.Name = "PondSignsGui"
gui.DisplayOrder = 1 -- under every menu
gui.ScreenInsets = Enum.ScreenInsets.None
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = player:WaitForChild("PlayerGui")

-- template is a BillboardGui with its size in studs. Returns the copy to fill in.
function PondSigns.add(template: BillboardGui, position: Vector3): any
	local frame = Instance.new("Frame")
	frame.Name = "Sign"
	frame.AnchorPoint = Vector2.one / 2
	frame.BackgroundTransparency = 1
	frame.Visible = false
	for _, child in template:GetChildren() do
		child:Clone().Parent = frame
	end
	frame.Parent = gui
	table.insert(signs, {
		Frame = frame,
		Position = position,
		Size = Vector2.new(template.Size.X.Scale, template.Size.Y.Scale),
		MaxDistance = template.MaxDistance,
	})
	return frame
end

-- After the camera moved, or the signs shake.
RunService:BindToRenderStep("PondSigns", Enum.RenderPriority.Camera.Value + 2, function()
	gui.Enabled = not UiStyle.isHudHidden()
	local camera = Workspace.CurrentCamera
	if not gui.Enabled or not camera then
		return
	end
	local pixelsAtOneStud = camera.ViewportSize.Y / (2 * math.tan(math.rad(camera.FieldOfView) / 2))
	for _, sign in signs do
		local place = camera:WorldToViewportPoint(sign.Position)
		local frame = sign.Frame
		frame.Visible = place.Z > 1 and place.Z < sign.MaxDistance
		if frame.Visible then
			local size = sign.Size * settings.OwnerSignScale * pixelsAtOneStud / math.clamp(place.Z, settings.OwnerSignNearest, settings.OwnerSignFarthest)
			frame.Position = UDim2.fromOffset(place.X, place.Y)
			frame.Size = UDim2.fromOffset(size.X, size.Y)
			frame.ZIndex = -math.round(place.Z) -- closer signs in front
		end
	end
end)

return PondSigns
