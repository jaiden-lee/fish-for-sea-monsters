-- Connects Beacon Falls to the game: ponds, training spots, signs, docks to cast from, shops and the spawn.
-- Run it with execute_luau in Edit mode, and run it again after the map was moved, scaled or built again.
-- It never changes anything in BeaconFalls. It only reads where things are, copies some pieces, and
-- replaces its own models: Map.Ponds, Map.Shops, Map.MapSpawn, and CastZones and Landing in Map.FishingHole.
-- So change a position here, not by hand in Studio.
--
-- Places are studs from the middle of the hole for a map of scale 1, and studs to the side of the
-- line from there to the pen. A positive side is clockwise, seen from above. Signs, piers and shops keep their size at any scale.

local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local map = Workspace.Map
local beacon = map.BeaconFalls
local hole = map.FishingHole
local Palette = require(ReplicatedStorage.Shared.Palette:Clone())
local Colors = Palette.Map
local STUD = "rbxassetid://97827022018809" -- Stud in src/Client/UiStyle.luau

-- Where there is room for the training spot of each pond. The camera stands on side Camera, away from palms.
-- At ponds 3 and 6 the crane is on the side of the training sign. Sign moves that sign away, or tall cranes touch it.
local TRAINING_PLACES = {
	{ Side = -34, Camera = 1 },
	{ Side = -34, Camera = 1 },
	{ Side = 35, Camera = -1, Sign = 13 },
	{ Side = -34, Camera = 1 },
	{ Side = -34, Camera = 1 },
	{ Side = 35, Camera = -1, Sign = 13 },
}
-- Up is from the sea to the middle of the deck. The deck is wider on the side of the crane, by twice Shift, so all of the crane stands on it.
local TRAINING = { Out = 100, Length = 24.3, Width = 19.2, Shift = -1.5, Up = 8.22 }
local SIGN = { Out = 94, Side = 14.5, Turn = 0 }
local SIGN_BY_STAIRS = { Out = 98.5, Side = 13.6, Turn = -28 } -- the fish limit sign of pond 6 is turned, so the lighthouse stairs stay free
local ARRIVE_OUT = 90 -- where the teleport drops players, looking at their pond
local DOCK_OUT = 52
local POND_SIZE = 80 -- the water inside the pontoons
local GRASS, PATH, DECK = 8.4, 8, 8.07 -- heights above the sea

local k = beacon:GetScale()
local center = beacon:GetPivot().Position
local flat = Vector3.new(1, 0, 1)

local function part(parent, name, size, frame, color, look)
	local new = Instance.new("Part")
	new.Name, new.Size, new.CFrame, new.Color = name, size, frame, color or Colors.Planks
	new.Anchored, new.CanTouch, new.CastShadow = true, false, false
	new.Material = Enum.Material.SmoothPlastic
	new.TopSurface, new.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if look == "Hidden" then
		new.Transparency, new.CanCollide, new.CanQuery = 1, false, false
	end
	new.Parent = parent
	return new
end

-- Square studs like the ones on the map. Faces that are too thin for a whole one stay plain.
local function studs(target, tile)
	for _, old in target:GetChildren() do
		if old:IsA("Texture") then
			old:Destroy()
		end
	end
	local s = target.Size
	local faces = { Top = { s.X, s.Z }, Bottom = { s.X, s.Z }, Front = { s.X, s.Y }, Back = { s.X, s.Y }, Left = { s.Z, s.Y }, Right = { s.Z, s.Y } }
	for face, size in faces do
		if math.min(size[1], size[2]) >= tile * 0.9 then
			local texture = Instance.new("Texture")
			texture.Face, texture.Texture = Enum.NormalId[face], STUD
			-- Whole studs only, so none are cut off at an edge.
			texture.StudsPerTileU = size[1] / math.max(1, math.round(size[1] / tile))
			texture.StudsPerTileV = size[2] / math.max(1, math.round(size[2] / tile))
			texture.Transparency = 0.8
			texture.Parent = target
		end
	end
	return target
end

-- A copy of one of the map's own meshes.
local function piece(source, parent, name, size, frame)
	local new = source:Clone()
	new.Name, new.Size, new.CFrame = name, size, frame
	for _, tag in new:GetTags() do
		new:RemoveTag(tag) -- so MapMotion leaves it alone
	end
	new.Parent = parent
	return new
end

local function copy(source, parent, frame)
	local new = source:Clone()
	new.CFrame = frame
	new.Parent = parent
	return new
end

local function newModel(name)
	local model = Instance.new("Model")
	model.Name = name
	-- Scripts on the client need all of it, wherever the player is.
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	return model
end

-- The first time, everything the game used on the old test map is put aside.
local template = map.Ponds.Pond1
if not template:GetAttribute("IsOnMap") then
	local old = Instance.new("Folder")
	old.Name = "OldTestMap"
	old.Parent = map
	for _, list in { map.Ponds:GetChildren(), map.Shops:GetChildren(), { hole.Water, hole.CastSpot, hole.CastZone } } do
		for _, object in list do
			object.Parent = old
		end
	end
	Workspace.SpawnLocation.Enabled = false
end
local boards = {
	RodShop = (map.Shops:FindFirstChild("RodShop") or map.OldTestMap.RodShop).Board,
	SellShop = (map.Shops:FindFirstChild("SellShop") or map.OldTestMap.SellShop).Board,
}

local function makeSign(pond, name, frame, color, postPiece)
	local sign = Instance.new("Model")
	sign.Name = name
	studs(part(sign, "Frame", Vector3.new(12, 6.6, 0.6), frame * CFrame.new(0, 6.4, 0), Colors.Beam), 1.35)
	copy(template[name].Board, sign, frame * CFrame.new(0, 6.4, 0)).Color = Colors.BeamDark
	for _, x in { -6.4, 6.4 } do
		piece(postPiece, sign, "Post", Vector3.new(2.3, 10.4, 2.3), frame * CFrame.new(x, 5.2, 0))
		part(sign, "Cap", Vector3.new(2.5, 1, 2.5), frame * CFrame.new(x, 10.9, 0), color)
	end
	sign.Parent = pond
end

local function makeTraining(pond, deckFrame, color, station)
	local from = template.TrainingSpot
	local fromStand = from.StandSpot.CFrame
	local stand = deckFrame * CFrame.new(-1, 3.5, 6)
	local spot = Instance.new("Model")
	spot.Name = "TrainingSpot"
	local function moved(source, parent)
		return copy(source, parent, stand * fromStand:ToObjectSpace(source.CFrame))
	end

	-- The pier is two of the map's decks without posts on top, because a post would stick through the crane.
	local pierFrame = deckFrame * CFrame.new(TRAINING.Shift, 0, 0)
	part(spot, "Deck", Vector3.new(TRAINING.Width, 1, TRAINING.Length), pierFrame).Transparency = 1
	local half, height = TRAINING.Length / 2, 14.8
	for _, side in { -1, 1 } do
		local frame = pierFrame * CFrame.new(0, 0.5 - height / 2, side * half / 2) * CFrame.Angles(0, math.pi / 2, 0)
		piece(station.LinkDeck, spot, "DeckLook", Vector3.new(half, height, TRAINING.Width), frame)
	end
	for _, at in { Vector3.new(-8.6, 1.3, -11.1), Vector3.new(8.6, 1.3, -11.1), Vector3.new(8.6, 1.3, 11.1) } do
		studs(part(spot, "Bollard", Vector3.new(1.6, 1.6, 1.6), pierFrame * CFrame.new(at), Colors.BeamDark), 1.6)
	end
	-- The anchor drops down inside this, so nobody sees it in the sea.
	local wellHeight = deckFrame.Position.Y - 0.9 - (beacon.WaterSheets.SeaFloor.Position.Y - 1)
	studs(part(spot, "Well", Vector3.new(11.6, wellHeight, 11.6), deckFrame * CFrame.new(0, -0.9 - wellHeight / 2, -3), Colors.Cliff), 2.7)

	for _, name in { "StandSpot", "Grip", "Zone" } do
		moved(from[name], spot)
	end
	-- The pad ends before the feet of the crane.
	spot.Zone.Size, spot.Zone.CFrame = Vector3.new(8.4, 0.2, 6), stand * CFrame.new(1.3, -2.9, 0.5)
	spot.Zone.Color, spot.Zone.TopSurface = color, Enum.SurfaceType.Smooth
	studs(spot.Zone, 1.5)
	-- The markers and hitboxes of the anchor station. TrainingAnchor.local.luau adds the station itself.
	for _, source in from:GetChildren() do
		if table.find({ "Pulley", "Coil", "AnchorTop", "StationHitbox" }, source.Name) then
			moved(source, spot)
		end
	end
	part(spot, "CameraSpot", Vector3.one, deckFrame * CFrame.new(5.6, 8.7, 20.8) * CFrame.fromOrientation(math.rad(-2), math.rad(15.8), 0), nil, "Hidden")

	local holeFolder = Instance.new("Folder")
	holeFolder.Name = "Hole"
	holeFolder.Parent = spot
	for _, source in from.Hole:GetChildren() do
		local new = moved(source, holeFolder)
		new.TopSurface = Enum.SurfaceType.Smooth
		if new.Name == "Rim" then
			new.Color = Colors.Stone
			-- One corner of the rim makes room for a foot of the crane.
			if (stand:PointToObjectSpace(new.Position) - Vector3.new(-3.5, -2.75, -5.5)).Magnitude < 0.1 then
				new.Size, new.CFrame = Vector3.new(1, 0.5, 0.55), stand * CFrame.new(-3.5, -2.75, -5.725)
			end
		end
	end

	spot.Parent = pond
end

local ponds = {}
local zones = newModel("CastZones")
for index, place in TRAINING_PLACES do
	local trainingSide = math.sign(place.Side)
	local station = beacon[`Station{index}`]
	local pen = station.PenFloor.Position
	local out = ((pen - center) * flat).Unit
	local right = Vector3.new(-out.Z, 0, out.X)
	local function at(distance, side, height)
		return center + (out * distance + right * side + Vector3.yAxis * height) * k
	end
	local water = nil
	for _, sheet in beacon.WaterSheets:GetChildren() do
		if sheet.Name == "PenWater" and ((sheet.Position - pen) * flat).Magnitude < 5 then
			water = sheet
		end
	end
	local color = station.ToeStripe.Color

	local pond = newModel(`Pond{index}`)
	pond:SetAttribute("OwnerColor", color)
	pond:SetAttribute("IsOnMap", true)
	-- The surface of the water, for the scripts. The pond itself is the map's.
	local surface = Vector3.new(pen.X, water.Position.Y + 0.1, pen.Z)
	part(pond, "Floor", Vector3.new(POND_SIZE * k, 0.2, POND_SIZE * k), CFrame.lookAt(surface, surface - out), Colors.Shallows, "Hidden")
	local arrive = at(ARRIVE_OUT, 0, PATH)
	part(pond, "Arrive", Vector3.new(4, 0.2, 4), CFrame.lookAt(arrive, arrive + out), nil, "Hidden")

	for name, side in { TrainingSign = trainingSide, FishLimitSign = -trainingSide } do
		local spot = if index == 6 and name == "FishLimitSign" then SIGN_BY_STAIRS else SIGN
		local aside = if name == "TrainingSign" then place.Sign or spot.Side else spot.Side
		local ground = at(spot.Out, side * aside, GRASS)
		local frame = CFrame.lookAt(ground, ground - out) * CFrame.Angles(0, math.rad(spot.Turn), 0)
		makeSign(pond, name, frame, color, station.PenPost)
		if spot.Turn ~= 0 then -- one post stands in the sea
			part(pond[name], "Foot", Vector3.new(2.2, 12, 2.2), frame * CFrame.new(6.4, -5.9, 0), Colors.BeamDark)
			part(pond[name], "Foot", Vector3.new(2.2, 12, 2.2), frame * CFrame.new(-6.4, -5.9, 0), Colors.BeamDark)
		end
	end
	local deck = at(TRAINING.Out, place.Side, TRAINING.Up)
	makeTraining(pond, CFrame.lookAt(deck, deck + out), color, station)
	table.insert(ponds, pond)

	local dock = at(DOCK_OUT, 0, DECK + 0.1)
	studs(part(zones, `Dock{index}`, Vector3.new(10, 0.2, 7), CFrame.lookAt(dock, dock - out), Palette.Player.Green), 2)
end

-- Shops. The red stall sells rods. Fish are sold at the blue one.
local shops = {}
for name, stallName in { RodShop = "RodStall", SellShop = "BlueStall" } do
	local stall = beacon.Market[stallName]
	local front = -stall.CFrame.LookVector -- the meshes are turned around
	local ground = stall.Position * flat + Vector3.yAxis * (center.Y + PATH * k)
	local function before(distance, height)
		local place = ground + front * distance + Vector3.yAxis * height
		return CFrame.lookAt(place, place + front)
	end
	local shop = newModel(name)
	part(shop, "Zone", Vector3.new(16, 1, 10), before(12, 0.6), nil, "Hidden")
	studs(part(shop, "Pad", Vector3.new(14, 0.2, 8), before(12, 0.05), Colors.Planks), 2)
	local board = copy(boards[name], shop, before(7.2, 13.4))
	board.Color = Colors.BeamDark
	table.insert(shops, shop)
end

-- Between the stalls, in front of the arch, so the camera isn't behind its posts. The shop teleport uses the same place.
local arch = beacon.Market.Arch.Position
local toHole = ((center - arch) * flat).Unit
local start = arch * flat + toHole * 15 + Vector3.yAxis * (center.Y + PATH * k)
local spawnLocation = Workspace.SpawnLocation:Clone()
spawnLocation:ClearAllChildren()
spawnLocation.Name, spawnLocation.Enabled = "MapSpawn", true
spawnLocation.Size, spawnLocation.Transparency = Vector3.new(4, 0.2, 4), 1 -- small, so nobody spawns in a shop
spawnLocation.CanCollide, spawnLocation.CanQuery = false, false
spawnLocation.CFrame = CFrame.lookAt(start, start + toHole)

-- Now swap the old ones for the new ones.
map.Ponds:ClearAllChildren()
for _, pond in ponds do
	pond.Parent = map.Ponds
end
map.Shops:ClearAllChildren()
for _, shop in shops do
	shop.Parent = map.Shops
end
part(map.Shops, "Arrive", Vector3.new(4, 0.2, 4), spawnLocation.CFrame, nil, "Hidden")
for _, old in { map:FindFirstChild("MapSpawn"), hole:FindFirstChild("CastZones"), hole:FindFirstChild("Landing") } do
	old:Destroy()
end
spawnLocation.Parent = map
zones.Parent = hole
part(hole, "Landing", Vector3.one, CFrame.new(center + Vector3.yAxis * 0.2), nil, "Hidden") -- where hooks hit the water
return `{#ponds} ponds, {#zones:GetChildren()} docks, {#shops} shops`
