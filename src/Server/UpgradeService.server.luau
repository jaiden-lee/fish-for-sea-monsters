--!strict
-- The two upgrades on the signs in front of every pond: one more fish slot, and a better
-- anchor. Prices and limits are Upgrades in GameConfig. Clients only ask to buy.
--
-- The button on each sign has these attributes:
--   Upgrade  which upgrade it sells, set in Studio
--   Price    what the next one costs its owner, nil when there is nothing left to buy
-- Each pond in ReplicatedStorage.Ponds has the same for the training upgrade, for players who are
-- too far from the sign to have it loaded: TrainingPrice, and TrainingOffer, such as "+2 > +3".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared.CoinText)
local GameConfig = require(Shared.GameConfig)
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local settings = GameConfig.Upgrades
local ponds = ReplicatedStorage:WaitForChild("Ponds") -- made by PondService, which gives them to players
local pondModels = Workspace:WaitForChild("Map"):WaitForChild("Ponds")
local lastAction: { [Player]: number } = {}

type Upgrade = {
	Sign: string,
	Saved: "PondFishLimit" | "AnchorLevel", -- in PlayerData, and what new players start with in NewPlayer
	Prices: { FirstPrice: number, PriceGrowth: number, Max: number? },
	Describe: (number) -> string,
}

local UPGRADES: { [string]: Upgrade } = {
	FishLimit = {
		Sign = "FishLimitSign",
		Saved = "PondFishLimit",
		Prices = settings.FishLimit,
		Describe = tostring,
	},
	Training = {
		Sign = "TrainingSign",
		Saved = "AnchorLevel",
		Prices = settings.Training,
		Describe = function(level)
			return `+{level * GameConfig.Training.DepthPerGain}`
		end,
	},
}

-- The price of the next one, or nil at the maximum. Rounded to two digits, like 7,800.
local function nextPrice(upgrade: Upgrade, level: number): number?
	local prices = upgrade.Prices
	if prices.Max and level >= prices.Max then
		return nil
	end
	local bought = level - GameConfig.NewPlayer[upgrade.Saved]
	local exact = prices.FirstPrice * prices.PriceGrowth ^ bought
	local step = 10 ^ (math.floor(math.log10(exact)) - 1)
	return math.round(exact / step) * step
end

-- A free pond shows what a new player would get.
local function refreshSigns(pond: Instance)
	local owner = Players:GetPlayerByUserId(pond:GetAttribute("OwnerId") :: number)
	local data = owner and PlayerData.get(owner)
	for _, upgrade in UPGRADES do
		local level = if data then data[upgrade.Saved] else GameConfig.NewPlayer[upgrade.Saved]
		local price = nextPrice(upgrade, level)
		local gui = (pondModels :: any)[pond.Name][upgrade.Sign].Board.Gui
		gui.Button.Visible = price ~= nil
		gui.Button:SetAttribute("Price", price)
		local offer = `{upgrade.Describe(level)} > {upgrade.Describe(level + 1)}`
		if upgrade == UPGRADES.Training then
			pond:SetAttribute("TrainingOffer", offer)
			pond:SetAttribute("TrainingPrice", price)
		end
		if price then
			gui.Amount.Text = offer
			CoinText.setRow(gui.Button.Face.Money, CoinText.format(price))
		else
			gui.Amount.Text = `{upgrade.Describe(level)} (max)`
		end
	end
end

local function pondOf(player: Player): Instance?
	for _, pond in ponds:GetChildren() do
		if pond:GetAttribute("OwnerId") == player.UserId then
			return pond
		end
	end
	return nil
end

-- True when the player is alive and close enough to the sign to use it.
local function isAtSign(player: Player, pond: Instance, upgrade: Upgrade): boolean
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return false
	end
	local board = (pondModels :: any)[pond.Name][upgrade.Sign].Board :: BasePart
	return (root.Position - board.Position).Magnitude <= settings.Reach
end

local buyRemote = Instance.new("RemoteFunction")
buyRemote.Name = "BuyUpgrade"
buyRemote.OnServerInvoke = function(player: Player, name: unknown): boolean
	local upgrade = if typeof(name) == "string" then UPGRADES[name] else nil
	local now = os.clock()
	if not upgrade or now - (lastAction[player] or 0) < settings.MinSecondsBetweenActions then
		return false
	end
	lastAction[player] = now

	local data = PlayerData.get(player)
	local pond = pondOf(player)
	if not data or not pond or not isAtSign(player, pond, upgrade) then
		return false
	end
	local price = nextPrice(upgrade, data[upgrade.Saved])
	if not price or not PlayerData.buyUpgrade(player, upgrade.Saved, price) then
		return false
	end
	pond:SetAttribute("FishLimit", data.PondFishLimit)
	refreshSigns(pond)
	return true
end

for _, pond in ponds:GetChildren() do
	pond:GetAttributeChangedSignal("OwnerId"):Connect(function()
		refreshSigns(pond)
	end)
	refreshSigns(pond)
end
Players.PlayerRemoving:Connect(function(player)
	lastAction[player] = nil
end)
buyRemote.Parent = ReplicatedStorage
