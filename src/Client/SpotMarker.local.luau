--!strict
-- Shows where to stand to train: a glowing ring on the pad, and an icon with "Train" that floats over it.
-- Players only see it at their own pond, and it's gone while they fish or train.
-- The numbers are SpotMarker in GameConfig.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))
local PondSigns = require(script.Parent:WaitForChild("PondSigns"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local settings = GameConfig.SpotMarker
local ringMesh = ReplicatedStorage:WaitForChild("VfxMeshes"):WaitForChild("ShockRing") :: MeshPart
local template = Players.LocalPlayer
	:WaitForChild("PlayerGui")
	:WaitForChild("CollectionGui")
	:WaitForChild("SpotLabel") :: BillboardGui

local pond: Instance? = nil -- the one the marker is at
local pad: BasePart? = nil -- its color changes with the anchor
local middle = CFrame.new() -- of the top of the pad

local function newRing(name: string): MeshPart
	local ring = ringMesh:Clone()
	ring:ClearAllChildren() -- Neon can't have a picture
	ring.Name = name
	ring.Material = Enum.Material.Neon
	ring.Color = Palette.Marker
	ring.Anchored = true
	ring.CanCollide = false
	ring.CanQuery = false
	ring.CanTouch = false
	ring.CastShadow = false
	ring.Transparency = 1
	ring.Parent = Vfx.folder()
	return ring
end

local ring = newRing("SpotRing")
local wave = newRing("SpotWave") -- rises from the ring and fades, again and again
local label: any = nil

-- The pad can be unloaded while the player is far away, so its place is remembered.
local function findSpot(): boolean
	local mine = MyPond.get()
	if mine == pond then
		return pond ~= nil
	end
	if label then
		PondSigns.remove(label)
		label = nil
	end
	pond = nil
	local spot = if mine then MyPond.trainingSpot() else nil
	local zone = spot and spot:FindFirstChild("Zone")
	if not zone or not zone:IsA("BasePart") then
		return false
	end
	pond = mine
	pad = zone
	middle = zone.CFrame * CFrame.new(0, zone.Size.Y / 2, 0)
	label = PondSigns.add(template, function()
		local bob = if UiStyle.isCalm() then 0 else math.sin(os.clock() * settings.BobSpeed) * settings.BobHeight
		return middle.Position + Vector3.yAxis * (settings.LabelHeight + bob)
	end, { Nearest = settings.LabelNearest, Farthest = settings.LabelFarthest })
	return true
end

local function ringColor(): Color3
	if pad then
		local hue, saturation = pad.Color:ToHSV()
		if hue > 0.1 and hue < 0.18 and saturation > 0.5 then
			return Palette.MarkerOnYellow
		end
	end
	return Palette.Marker
end

local function place(part: MeshPart, width: number, height: number, transparency: number)
	part.Size = Vector3.new(width, settings.RingHeight, width)
	part.CFrame = middle * CFrame.new(0, height + settings.RingHeight / 2, 0)
	part.Transparency = transparency
	part.Color = ringColor()
end

RunService.PreRender:Connect(function()
	if not findSpot() or UiStyle.isHudHidden() then
		ring.Transparency = 1
		wave.Transparency = 1
		return
	end
	if UiStyle.isCalm() then
		place(ring, settings.RingWidth, 0, 0)
		wave.Transparency = 1
		return
	end
	local now = os.clock()
	place(ring, settings.RingWidth * (1 + settings.RingPulse * math.sin(now * settings.BobSpeed)), 0, 0)
	local alpha = now / settings.WaveTime % 1
	place(wave, settings.RingWidth, settings.WaveHeight * alpha, 0.35 + 0.65 * alpha)
end)
