--!strict
-- Everything we save about a player, with ProfileStore. Only this module changes it,
-- and it changes the moment something happens, so leaving at any time loses nothing.
--
-- To save something new, add a field to TEMPLATE. Players who already have a save
-- get the default the next time they join. Never rename or remove a field.
--
-- A player has no data until it's loaded, and none after they leave. Until then
-- get() is nil and nothing they do counts, so blank data never replaces a real save.
--
-- Clients see these attributes on the Player:
--   Doubloons        nil until the save is loaded
--   MaxDepth         meters
--   EquippedRod      key in GameConfig.Rods
--   OfflineSeconds, OfflineEarnings  what their pond earned while they were away
-- And two folders in the Player:
--   Discovered  an attribute that is true for the FishId of every kind of fish they ever
--               caught. The index shows it.
--   OwnedRods   an attribute that is true for every rod they own
--
-- In Studio this uses its own store, so testing never touches real players' saves.
-- Without "Enable Studio Access to API Services", ProfileStore only pretends to save.

local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared.GameConfig)
local FishingMath = require(Shared.FishingMath)
local FishTraits = require(Shared.FishTraits)
local ProfileStore = require(script.Parent:WaitForChild("ProfileStore")) :: any

export type Fish = {
	FishId: string, -- key in GameConfig.Fish
	Size: number, -- 1 to 100. Very old saves have "Normal", which load() turns into 1
	Mutation: string, -- key in GameConfig.Mutations, or "None"
	Weather: string?, -- key in GameConfig.WeatherMutations, or nil without one
	InPond: boolean, -- false when it's in the player's bag
	Keep: boolean?, -- true for one that can't be sold, or nil
}

export type Data = {
	Doubloons: number,
	MaxDepth: number, -- meters
	Fish: { [string]: Fish }, -- every fish they own, by its own id
	Caught: { [string]: { [string]: { [string]: number } } }, -- how many of each FishId, size name, Mutation
	PondFishLimit: number,
	AnchorLevel: number, -- 1 is the starter anchor
	OwnedRods: { [string]: boolean },
	EquippedRod: string,
	OwnedBaits: { [string]: boolean }, -- bought ones. A bait can be bought once its fish is in Caught
	EquippedBait: string,
	TutorialDone: boolean,
	TutorialStep: number, -- place in GameConfig.Tutorial.Steps
	LastPlayed: number, -- os.time(), 0 for a new player
}

local start = GameConfig.NewPlayer
local TEMPLATE: Data = {
	Doubloons = start.Doubloons,
	MaxDepth = start.MaxDepth,
	Fish = {},
	Caught = {},
	PondFishLimit = start.PondFishLimit,
	AnchorLevel = start.AnchorLevel,
	OwnedRods = { [start.Rod] = true },
	EquippedRod = start.Rod,
	OwnedBaits = { [start.Bait] = true },
	EquippedBait = start.Bait,
	TutorialDone = false,
	TutorialStep = 1,
	LastPlayed = 0,
}

local store = ProfileStore.New(if RunService:IsStudio() then "PlayerDataStudio" else "PlayerData", TEMPLATE)
local profiles: { [Player]: any } = {}
local loadCallbacks: { (Player, Data) -> () } = {}
local changeCallbacks: { (Player) -> () } = {}

local PlayerData = {}

function PlayerData.get(player: Player): Data?
	local profile = profiles[player]
	return if profile then profile.Data else nil
end

-- Runs callback for every player whose data is loaded, now and later.
function PlayerData.onLoad(callback: (Player, Data) -> ())
	table.insert(loadCallbacks, callback)
	for player, profile in profiles do
		task.spawn(callback, player, profile.Data)
	end
end

-- Runs callback right after a player gets deeper, buys something, or catches or moves a fish.
function PlayerData.onChange(callback: (Player) -> ())
	table.insert(changeCallbacks, callback)
end

local function changed(player: Player)
	for _, callback in changeCallbacks do
		callback(player)
	end
end

function PlayerData.addDoubloons(player: Player, amount: number)
	local data = PlayerData.get(player)
	if data then
		data.Doubloons += amount
		player:SetAttribute("Doubloons", data.Doubloons)
	end
end

function PlayerData.addDepth(player: Player, meters: number)
	local data = PlayerData.get(player)
	if data then
		data.MaxDepth = math.min(data.MaxDepth + meters, GameConfig.Fishing.MaxDepth)
		player:SetAttribute("MaxDepth", data.MaxDepth)
		changed(player)
	end
end

function PlayerData.train(player: Player, training: number)
	local data = PlayerData.get(player)
	if data then
		PlayerData.addDepth(player, FishingMath.depthAfterTraining(data.MaxDepth, training) - data.MaxDepth)
	end
end

-- Pays for one more fish slot or a better anchor. Returns false when they can't afford it.
function PlayerData.buyUpgrade(player: Player, field: "PondFishLimit" | "AnchorLevel", price: number): boolean
	local data = PlayerData.get(player)
	if not data or data.Doubloons < price then
		return false
	end
	PlayerData.addDoubloons(player, -price)
	data[field] += 1
	changed(player)
	return true
end

local function showDiscovered(player: Player, fishId: string)
	local folder = player:FindFirstChild("Discovered")
	if folder then
		folder:SetAttribute(fishId, true)
	end
end

-- Saves a fish the player just caught. Returns its id, or nil without loaded data.
function PlayerData.addCatch(player: Player, fishId: string, size: number, mutation: string, weather: string, keep: boolean?): string?
	local data = PlayerData.get(player)
	if not data then
		return nil
	end
	local id = HttpService:GenerateGUID(false)
	data.Fish[id] = {
		FishId = fishId,
		Size = size,
		Mutation = mutation,
		Weather = if weather ~= FishTraits.NO_MUTATION then weather else nil,
		InPond = false,
		Keep = if keep then true else nil,
	}

	local sizes = data.Caught[fishId] or {}
	data.Caught[fishId] = sizes
	local sizeName = FishTraits.sizeName(size)
	local mutations = sizes[sizeName] or {}
	sizes[sizeName] = mutations
	mutations[mutation] = (mutations[mutation] or 0) + 1
	showDiscovered(player, fishId)
	changed(player)
	return id
end

-- Moves a fish between the player's bag and pond.
function PlayerData.setInPond(player: Player, id: string, inPond: boolean)
	local data = PlayerData.get(player)
	if data and data.Fish[id] then
		data.Fish[id].InPond = inPond
		changed(player)
	end
end

-- Deletes a fish for good and pays for it. Returns false when it isn't in the player's bag, or
-- can't be sold. In the tutorial nothing can, so they never lose the fish they need.
function PlayerData.sellFish(player: Player, id: string, price: number): boolean
	local data = PlayerData.get(player)
	local fish = data and data.Fish[id]
	if not data or not fish or fish.InPond or fish.Keep or not data.TutorialDone then
		return false
	end
	data.Fish[id] = nil
	PlayerData.addDoubloons(player, price)
	return true
end

function PlayerData.equipRod(player: Player, rodId: string)
	local data = PlayerData.get(player)
	if data then
		data.EquippedRod = rodId
		player:SetAttribute("EquippedRod", rodId)
	end
end

local function showOwnedRod(player: Player, rodId: string)
	local folder = player:FindFirstChild("OwnedRods")
	if folder then
		folder:SetAttribute(rodId, true)
	end
end

-- Pays for a rod and gives it to the player. Returns false when they own it or can't afford it.
function PlayerData.buyRod(player: Player, rodId: string, price: number): boolean
	local data = PlayerData.get(player)
	if not data or data.OwnedRods[rodId] or data.Doubloons < price then
		return false
	end
	PlayerData.addDoubloons(player, -price)
	data.OwnedRods[rodId] = true
	showOwnedRod(player, rodId)
	changed(player)
	return true
end

-- The ids of the fish in the pond or in the bag. Leaves out fish that aren't in the
-- game anymore. They stay saved, in case they come back.
function PlayerData.fishIds(data: Data, inPond: boolean): { string }
	local ids = {}
	for id, fish in data.Fish do
		if fish.InPond == inPond and GameConfig.Fish[fish.FishId] then
			table.insert(ids, id)
		end
	end
	table.sort(ids) -- so the bag looks the same every time
	return ids
end

-- Fish caught before sizes were numbers.
local function updateOldFish(data: Data)
	for _, fish in data.Fish do
		if typeof(fish.Size) ~= "number" then
			fish.Size = GameConfig.FishSize.Min
		end
	end
end

-- The three test rods from before the real ones, and the new rod with the same dice.
local OLD_RODS = { Twig = "Dockside", Reef = "Regalia", Leviathan = "Foundry" }

-- Rods owned or equipped before the real ones came. Everyone also owns the starter rod.
local function updateOldRods(data: Data)
	for old, new in OLD_RODS do
		if data.OwnedRods[old] then
			data.OwnedRods[old] = nil
			data.OwnedRods[new] = true
		end
		if data.EquippedRod == old then
			data.EquippedRod = new
		end
	end
	data.OwnedRods[start.Rod] = true
end

-- Depth and anchors had no end before.
local function applyLimits(data: Data)
	data.MaxDepth = math.min(data.MaxDepth, GameConfig.Fishing.MaxDepth)
	data.AnchorLevel = math.min(data.AnchorLevel, #GameConfig.Anchors)
end

-- Pays for the time since the player was last here, at a part of the normal rate.
local function payOffline(player: Player, data: Data)
	local now = os.time()
	if data.LastPlayed > 0 then
		local seconds = math.clamp(now - data.LastPlayed, 0, GameConfig.Offline.MaxSeconds)
		local perSecond = 0
		for _, id in PlayerData.fishIds(data, true) do
			local fish = data.Fish[id]
			perSecond += FishTraits.income(fish.FishId, fish.Size, fish.Mutation, fish.Weather or FishTraits.NO_MUTATION)
		end
		local earnings = math.floor(perSecond * seconds * GameConfig.Offline.Rate)
		data.Doubloons += earnings
		player:SetAttribute("OfflineSeconds", seconds)
		player:SetAttribute("OfflineEarnings", earnings)
	end
	data.LastPlayed = now
end

-- In Studio, someone can play with a test save, and their own one stays as it is. This keeps which one, by user id.
local testSaves = if RunService:IsStudio() then DataStoreService:GetDataStore("StudioTestSaves") else nil

-- From the next playtest on. A new name starts as a new player, and nil goes back to their own save.
function PlayerData.setTestSave(player: Player, name: string?)
	if testSaves then
		testSaves:SetAsync(tostring(player.UserId), name or "")
	end
end

local function saveKey(player: Player): string
	if testSaves then
		local ok, name = pcall(testSaves.GetAsync, testSaves, tostring(player.UserId))
		if ok and typeof(name) == "string" and name ~= "" then
			print(`Playing with a test save. Type "/tutorial off" in the chat to go back to your own.`)
			return `Test_{player.UserId}_{name}`
		end
	end
	return `User_{player.UserId}`
end

local function load(player: Player)
	-- Keeps trying for as long as the player is here. It also waits for another server
	-- to finish saving them, so two servers never use the same save.
	local profile = store:StartSessionAsync(saveKey(player), {
		Cancel = function()
			return player.Parent ~= Players
		end,
	})
	if not profile then
		player:Kick("Your save couldn't be loaded. Nothing is lost, please rejoin.")
		return
	end

	profile:AddUserId(player.UserId) -- so Roblox can find this data for deletion requests
	profile:Reconcile() -- fills in fields that are newer than the save
	profile.OnSave:Connect(function()
		profile.Data.LastPlayed = os.time()
	end)
	profile.OnSessionEnd:Connect(function()
		profiles[player] = nil
		player:Kick(if ProfileStore.IsClosing
			then "This server is restarting. Your game is saved, please rejoin."
			else "You joined from somewhere else, so this game was saved and closed.")
	end)

	if player.Parent ~= Players then
		profile:EndSession()
		return
	end

	local data = profile.Data :: Data
	updateOldFish(data)
	updateOldRods(data)
	applyLimits(data)
	payOffline(player, data)

	local discovered = Instance.new("Folder")
	discovered.Name = "Discovered"
	discovered.Parent = player
	for fishId in data.Caught do
		showDiscovered(player, fishId)
	end
	local ownedRods = Instance.new("Folder")
	ownedRods.Name = "OwnedRods"
	ownedRods.Parent = player
	for rodId in data.OwnedRods do
		showOwnedRod(player, rodId)
	end
	profiles[player] = profile
	player:SetAttribute("EquippedRod", data.EquippedRod)
	player:SetAttribute("MaxDepth", data.MaxDepth)
	player:SetAttribute("Doubloons", data.Doubloons)
	for _, callback in loadCallbacks do
		task.spawn(callback, player, data)
	end
end

Players.PlayerAdded:Connect(load)
for _, player in Players:GetPlayers() do
	task.spawn(load, player)
end
-- ProfileStore does the same for everyone when the server shuts down.
Players.PlayerRemoving:Connect(function(player)
	local profile = profiles[player]
	if profile then
		profile:EndSession()
	end
end)

return PlayerData
