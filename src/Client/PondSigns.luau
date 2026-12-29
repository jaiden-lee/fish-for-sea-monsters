--!strict
-- Draws the sign of every pond, and the text over held fish, on the screen, right where it would float in the world.
-- That way fish, water and scenery can never hide it. The menus stay on top of it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local settings = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig")).Pond
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local PondSigns = {}

type Sign = {
	Frame: Frame,
	Position: () -> Vector3,
	Size: Vector2, -- studs
	Nearest: number, -- closer than this it doesn't get bigger on the screen
	Farthest: number,
	MaxDistance: number,
	KeepOnScreen: boolean,
}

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
-- With a function for its position it follows something, and has its real size at every distance.
-- limits, in studs, stops it from getting bigger or smaller on the screen than it is there. With KeepOnScreen it goes
-- to the left or right when its place is out of view, and its Side attribute is -1 or 1 then, and otherwise 0.
function PondSigns.add(template: BillboardGui, position: Vector3 | (() -> Vector3), limits: { Nearest: number, Farthest: number, KeepOnScreen: boolean? }?): any
	local follows = type(position) == "function"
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
		Position = if type(position) == "function" then position else function()
			return position
		end,
		Size = Vector2.new(template.Size.X.Scale, template.Size.Y.Scale) * (if follows then 1 else settings.OwnerSignScale),
		Nearest = if limits then limits.Nearest elseif follows then 1 else settings.OwnerSignNearest,
		Farthest = if limits then limits.Farthest elseif follows then math.huge else settings.OwnerSignFarthest,
		MaxDistance = template.MaxDistance,
		KeepOnScreen = limits ~= nil and limits.KeepOnScreen == true,
	})
	return frame
end

-- frame is what add returned.
function PondSigns.remove(frame: Frame)
	for index, sign in signs do
		if sign.Frame == frame then
			table.remove(signs, index)
			break
		end
	end
	frame:Destroy()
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
		local position = sign.Position()
		local place, isInView = camera:WorldToViewportPoint(position)
		local frame = sign.Frame
		if sign.KeepOnScreen then
			local side = if isInView then 0 elseif camera.CFrame:PointToObjectSpace(position).X < 0 then -1 else 1
			frame:SetAttribute("Side", side)
			if side ~= 0 then
				local screen = camera.ViewportSize * Vector2.new(0.5 + side * settings.OffScreenX, settings.OffScreenY)
				place = Vector3.new(screen.X, screen.Y, sign.Nearest)
			end
		end
		frame.Visible = place.Z > 1 and place.Z < sign.MaxDistance
		if frame.Visible then
			local size = sign.Size * pixelsAtOneStud / math.clamp(place.Z, sign.Nearest, sign.Farthest)
			frame.Position = UDim2.fromOffset(place.X, place.Y)
			frame.Size = UDim2.fromOffset(size.X, size.Y)
			frame.ZIndex = -math.round(place.Z) -- closer signs in front
		end
	end
end)

return PondSigns
