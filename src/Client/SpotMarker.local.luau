--!strict
-- Shows where to go: a glowing ring on the ground, and an icon with a word that floats over it.
-- It's at the spot of the current tutorial step, and otherwise at the player's own training spot.
-- Players only see their own, and it's gone while they fish or train. The numbers are SpotMarker in GameConfig.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local PondSigns = require(script.Parent:WaitForChild("PondSigns"))
local TutorialGuide = require(script.Parent:WaitForChild("TutorialGuide"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local settings = GameConfig.SpotMarker
local ringMesh = ReplicatedStorage:WaitForChild("VfxMeshes"):WaitForChild("ShockRing") :: MeshPart
local template = Players.LocalPlayer
	:WaitForChild("PlayerGui")
	:WaitForChild("CollectionGui")
	:WaitForChild("SpotLabel") :: BillboardGui

local spot: TutorialGuide.Spot? = nil -- where the marker is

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

-- The spot of the tutorial step, or their own training spot when there is none.
local function findSpot(): boolean
	local title = if spot then spot.Title else nil
	local step = TutorialGuide.step()
	local isLoading = Players.LocalPlayer:GetAttribute("TutorialStep") == nil
	local found = if isLoading then nil elseif step ~= "" then TutorialGuide.spot() else TutorialGuide.trainingSpot()
	spot = found
	if label and (not found or found.Title ~= title) then
		PondSigns.remove(label)
		label = nil
	end
	if found and not label then
		label = PondSigns.add(template, function()
			local bob = if UiStyle.isCalm() then 0 else math.sin(os.clock() * settings.BobSpeed) * settings.BobHeight
			return (spot :: TutorialGuide.Spot).Place.Position + Vector3.yAxis * (settings.LabelHeight + bob)
		end, { Nearest = settings.LabelNearest, Farthest = settings.LabelFarthest, KeepOnScreen = step ~= "" })
		UiStyle.setIcon(label.Badge.Icon, found.Icon)
		UiStyle.fill(label.Badge, Palette.Ui.Fills[found.Fill])
	end
	if found then
		local side = label:GetAttribute("Side")
		label.Title.Text = if side == -1 then `< {found.Title}` elseif side == 1 then `{found.Title} >` else found.Title
	end
	return found ~= nil
end

local function ringColor(): Color3
	local pad = if spot then spot.Pad else nil
	if not pad then
		return Palette.MarkerOnYellow -- on the sand
	end
	local hue, saturation = pad.Color:ToHSV()
	return if hue > 0.1 and hue < 0.18 and saturation > 0.5 then Palette.MarkerOnYellow else Palette.Marker
end

local function place(part: MeshPart, width: number, height: number, transparency: number)
	part.Size = Vector3.new(width, settings.RingHeight, width)
	part.CFrame = (spot :: TutorialGuide.Spot).Place * CFrame.new(0, height + settings.RingHeight / 2, 0)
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
