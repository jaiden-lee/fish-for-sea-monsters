--!strict
-- What a new player should do now, and where. TutorialController shows the line of text and the arrows,
-- and SpotMarker the ring and icon at the spot. The server decides the step, in Tutorial.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))

export type Spot = {
	Place: CFrame, -- on the ground
	Icon: string,
	Title: string,
	Fill: string, -- in Palette.Ui.Fills
	Pad: BasePart?, -- what the ring lies on, or nil for the sand
}

local settings = GameConfig.Tutorial
local player = Players.LocalPlayer
local inventory = player:WaitForChild("Inventory")
local map = Workspace:WaitForChild("Map")
local pondModels = map:WaitForChild("Ponds")
local shops = map:WaitForChild("Shops")
local castZones = map:WaitForChild("FishingHole"):WaitForChild("CastZones")

local TutorialGuide = {}

local FINISH = "Finish" -- only here: for a moment after the last step it shows the way to the next region
local finishUntil = 0
local lastStep: string? = nil

local function topOf(part: BasePart): CFrame
	return part.CFrame * CFrame.new(0, part.Size.Y / 2, 0)
end

-- The name of the step, or "" without one.
function TutorialGuide.step(): string
	local step = player:GetAttribute("TutorialStep") :: string? or ""
	return if step == "" and os.clock() < finishUntil then FINISH else step
end

-- True until the last step is done. The other messages and most of the choices wait for that.
function TutorialGuide.isActive(): boolean
	return (player:GetAttribute("TutorialStep") :: string? or "") ~= ""
end

local function rootPart(): BasePart?
	local character = player.Character
	return if character then character:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
end

local function nearestDock(): Spot?
	local root = rootPart()
	local best: BasePart? = nil
	local bestDistance = math.huge
	for _, zone in castZones:GetChildren() do
		local distance = if root and zone:IsA("BasePart") then (zone.Position - root.Position).Magnitude else math.huge
		if distance < bestDistance then
			best, bestDistance = zone :: BasePart, distance
		end
	end
	return if best then { Place = topOf(best), Icon = "Bobber", Title = "Fish", Fill = "Green", Pad = best } else nil
end

-- The training spot of their own pond.
function TutorialGuide.trainingSpot(): Spot?
	local spot = MyPond.trainingSpot()
	local zone = spot and spot:FindFirstChild("Zone")
	if not zone or not zone:IsA("BasePart") then
		return nil
	end
	return { Place = topOf(zone), Icon = "Anchor", Title = "Train", Fill = "Blue", Pad = zone }
end

-- Where the current step is. Nil without one, or while the map loads.
function TutorialGuide.spot(): Spot?
	local step = TutorialGuide.step()
	if step == "Catch" or step == "Lucky" or step == FINISH then
		return nearestDock()
	elseif step == "Rod" then
		local pad = (shops :: any).RodShop:FindFirstChild("Pad")
		return if pad then { Place = topOf(pad), Icon = "Shop", Title = "Rods", Fill = "Green", Pad = pad } else nil
	elseif step == "Train" then
		return TutorialGuide.trainingSpot()
	end
	local pond = MyPond.get()
	local model = pond and pondModels:FindFirstChild(pond.Name) :: any
	local arrive = model and model:FindFirstChild("Arrive")
	if not arrive then
		return nil
	elseif step == "Place" or step == "PlaceLucky" then
		-- On the water, a bit in from the shore.
		local shore, middle = topOf(arrive).Position, model.Floor.Position
		local place = CFrame.new(shore:Lerp(Vector3.new(middle.X, shore.Y, middle.Z), settings.PlaceAt))
		return { Place = place, Icon = "Pond", Title = "Place", Fill = "Orange" }
	elseif step == "Anchor" then
		local board: BasePart? = model.TrainingSign:FindFirstChild("Board")
		if board then
			local front = board.Position + board.CFrame.LookVector * GameConfig.Travel.SignDistance
			local place = CFrame.new(front.X, topOf(arrive).Y, front.Z)
			return { Place = place, Icon = "Anchor", Title = "Upgrade", Fill = "Blue" }
		end
	end
	return nil
end

local function isHoldingFish(): boolean
	return inventory:FindFirstChild(inventory:GetAttribute("Held") :: string) ~= nil
end

-- Close enough to their own pond to place a fish in it.
local function isAtPond(): boolean
	local root, pond = rootPart(), MyPond.get()
	local model = pond and pondModels:FindFirstChild(pond.Name) :: any
	local floor = model and model:FindFirstChild("Floor") :: BasePart?
	return root ~= nil and floor ~= nil and ((root.Position - floor.Position) * Vector3.new(1, 0, 1)).Magnitude < settings.TapTextAt
end

local function placeText(fishId: string, praise: string): string
	local name = GameConfig.Fish[fishId].Name
	if isHoldingFish() and isAtPond() then
		return `Tap the water to put your {name} in!`
	end
	return if isHoldingFish()
		then `{praise} Put your {name} in your pond to earn money`
		else `Pick your {name} at the bottom, then put it in your pond`
end

-- One short line, or "" without a step.
function TutorialGuide.text(): string
	local step = TutorialGuide.step()
	local nextRegion = GameConfig.Regions[2]
	local isTraining = player:GetAttribute("IsTraining") == true
	if step == "Catch" then
		return "Follow the arrows and catch your first fish!"
	elseif step == "Place" then
		return placeText(settings.FirstFish, "Nice catch!")
	elseif step == "Rod" then
		return `You got {CoinText.format(settings.Bonus)} doubloons! Buy the {GameConfig.Rods[settings.Rod].Name} rod`
	elseif step == "Anchor" then
		return `Buy the {GameConfig.Anchors[2].Name} anchor to train faster`
	elseif step == "Train" then
		return if isTraining
			then `Reach {nextRegion.Name}! Tap x2 when it shows`
			else `Step on the ring and train to reach {nextRegion.Name}`
	elseif step == "Lucky" then
		return if isTraining then `{nextRegion.Name} is open! Press LEAVE` else "Fish again, now with beginner's luck!"
	elseif step == "PlaceLucky" then
		return placeText(settings.LuckyFish, "Wow!")
	elseif step == FINISH then
		return `You're ready! Now fish in {nextRegion.Name}`
	end
	return ""
end

player:GetAttributeChangedSignal("TutorialStep"):Connect(function()
	local step = player:GetAttribute("TutorialStep") :: string?
	if step == "" and lastStep == settings.Steps[#settings.Steps] then
		finishUntil = os.clock() + settings.FinishTime
	end
	lastStep = step
end)
lastStep = player:GetAttribute("TutorialStep") :: string?
-- Their next cast ends it too.
player:GetAttributeChangedSignal("InScene"):Connect(function()
	if player:GetAttribute("InScene") then
		finishUntil = 0
	end
end)

return TutorialGuide
