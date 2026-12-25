--!strict
-- Shows the fish and the owner of every pond, and lets this player place the fish
-- they hold anywhere in their own pond and pick it up again.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local PondMath = require(Shared:WaitForChild("PondMath"))
local PondFish = require(script.Parent:WaitForChild("PondFish"))

local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local placeRemote = ReplicatedStorage:WaitForChild("PlaceFish") :: RemoteFunction
local pickUpRemote = ReplicatedStorage:WaitForChild("PickUpFish") :: RemoteFunction
local inventory = player:WaitForChild("Inventory")

local gui = player:WaitForChild("PlayerGui"):WaitForChild("CollectionGui") :: any
local fishLabel = gui:WaitForChild("FishLabel") :: BillboardGui
local ownerSign = gui:WaitForChild("OwnerSign") :: BillboardGui
local placeButton = gui:WaitForChild("PlaceButton")

local inputContext = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("PondContext") :: InputContext
local placeAction = inputContext:WaitForChild("Place") :: InputAction

local world = Instance.new("Folder")
world.Name = "PondFish"
world.Parent = Workspace

type Shown = { Fish: PondFish.PondFish, Anchor: BasePart, Prompt: ProximityPrompt }
local shown: { [Instance]: Shown } = {}

local function myPond(): Instance?
	for _, pond in ponds:GetChildren() do
		if pond:GetAttribute("OwnerId") == player.UserId then
			return pond
		end
	end
	return nil
end

local function isFull(pond: Instance): boolean
	return #pond:GetChildren() >= pond:GetAttribute("FishLimit") :: number
end

-- The name of the fish in the player's hand, or nil when it isn't a fish.
local function heldFishName(): string?
	local item = inventory:FindFirstChild(inventory:GetAttribute("Held") :: string)
	local fishId = item and item:GetAttribute("FishId") :: string?
	return if fishId then GameConfig.Fish[fishId].Name else nil
end

local function newAnchor(name: string, position: Vector3): BasePart
	local anchor = Instance.new("Part")
	anchor.Name = name
	anchor.Size = Vector3.one
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.Position = position
	anchor.Parent = world
	return anchor
end

-- Placing and picking up share a key, so only one of them works at a time:
-- with a fish in hand you place, unless the pond is full.
local function refreshPrompts()
	local pond = myPond()
	local canPickUp = pond ~= nil
		and not player:GetAttribute("IsFishing")
		and (heldFishName() == nil or isFull(pond))
	for fish, entry in shown do
		entry.Prompt.Enabled = canPickUp and fish.Parent == pond
	end
end

local function showFish(pond: Instance, fish: Instance)
	local fishId = fish:GetAttribute("FishId") :: string
	local home = pond:GetAttribute("Frame") :: CFrame
		* CFrame.new(fish:GetAttribute("X") :: number, 0, fish:GetAttribute("Z") :: number)
	-- Its id makes every fish move at a different moment.
	local seed = tonumber(string.sub(fish.Name, 1, 4), 16) or 0

	local anchor = newAnchor("PromptAnchor", home.Position + Vector3.new(0, 2, 0))
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Pick up"
	prompt.ObjectText = GameConfig.Fish[fishId].Name
	prompt.MaxActivationDistance = GameConfig.Pond.PickUpDistance
	prompt.RequiresLineOfSight = false
	prompt.Enabled = false
	prompt.Parent = anchor
	prompt.Triggered:Connect(function()
		pcall(function()
			pickUpRemote:InvokeServer(fish.Name)
		end)
	end)

	shown[fish] = { Fish = PondFish.new(fishId, home, seed, fishLabel, world), Anchor = anchor, Prompt = prompt }
	refreshPrompts()
end

local function hideFish(fish: Instance)
	local entry = shown[fish]
	if entry then
		shown[fish] = nil
		entry.Fish:destroy()
		entry.Anchor:Destroy()
	end
	refreshPrompts()
end

local function watchPond(pond: Instance)
	local size = pond:GetAttribute("Size") :: Vector3
	local above = CFrame.new(0, GameConfig.Pond.OwnerSignHeight, -size.Z / 2) -- over the entrance
	local anchor = newAnchor("SignAnchor", (pond:GetAttribute("Frame") :: CFrame * above).Position)

	local sign = ownerSign:Clone() :: any
	sign.Avatar.Ring.Color = pond:GetAttribute("OwnerColor") or Palette.Pearl
	sign.Adornee = anchor
	sign.Enabled = true
	sign.Parent = anchor

	local function refreshOwner()
		local owner = Players:GetPlayerByUserId(pond:GetAttribute("OwnerId") :: number)
		sign.Title.Text = if owner then owner.DisplayName else "Free pond"
		sign.Avatar.Visible = owner ~= nil
		sign.Money.Visible = owner ~= nil
		if owner then
			sign.Avatar.Image = `rbxthumb://type=AvatarHeadShot&id={owner.UserId}&w=150&h=150`
		end
		refreshPrompts()
	end
	local function refreshEarning()
		CoinText.setRow(sign.Money, `{CoinText.format(pond:GetAttribute("Earning") :: number)}/s`)
	end

	pond:GetAttributeChangedSignal("OwnerId"):Connect(refreshOwner)
	pond:GetAttributeChangedSignal("Earning"):Connect(refreshEarning)
	pond:GetAttributeChangedSignal("FishLimit"):Connect(refreshPrompts)
	-- The owner's Player can arrive after their pond does.
	Players.PlayerAdded:Connect(refreshOwner)
	refreshOwner()
	refreshEarning()

	pond.ChildAdded:Connect(function(fish)
		showFish(pond, fish)
	end)
	pond.ChildRemoved:Connect(hideFish)
	for _, fish in pond:GetChildren() do
		showFish(pond, fish)
	end
end

-- The place button -----------------------------------------------------------

local placing = false

local buttonBottom = placeButton.Position.Y.Offset -- from the bottom of a full-size screen

local function resizePlaceButton()
	local settings = GameConfig.Pond
	local scale = math.clamp(gui.AbsoluteSize.Y / settings.ButtonFullSizeScreenHeight, settings.ButtonMinScale, 1)
	placeButton.Scale.Scale = scale
	placeButton.Position = UDim2.new(0.5, 0, 1, buttonBottom * scale)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resizePlaceButton)
resizePlaceButton()

-- Shows the button while this player stands in their pond with a fish in hand.
local function refreshPlaceButton()
	local pond = myPond()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local fishName = heldFishName()
	local show = pond ~= nil
		and root ~= nil
		and fishName ~= nil
		and not player:GetAttribute("IsFishing")
		and not player:GetAttribute("BackpackOpen")
		and PondMath.isInPond(
			pond:GetAttribute("Frame") :: CFrame,
			pond:GetAttribute("Size") :: Vector3,
			(root :: BasePart).Position,
			0
		)
	placeButton.Visible = show
	inputContext.Enabled = show
	if not show or not pond then
		return
	end

	local full = isFull(pond)
	local hasKeyboard = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	placeButton.Title.Text = if full
		then "Pond is full"
		elseif hasKeyboard then `[E] Place {fishName}`
		else `Place {fishName}`
	placeButton.Count.Text = `{#pond:GetChildren()}/{pond:GetAttribute("FishLimit")} fish`
	local textColor = if full then Palette.Pearl else Palette.Ink
	placeButton.BackgroundColor3 = if full then Palette.Muted else Palette.Lure
	placeButton.Title.TextColor3 = textColor
	placeButton.Count.TextColor3 = textColor
end

placeAction.Pressed:Connect(function()
	local pond = myPond()
	if placing or not pond or isFull(pond) or UserInputService:GetFocusedTextBox() then
		return
	end
	placing = true
	pcall(function()
		placeRemote:InvokeServer()
	end)
	placing = false
end)

-- The button that players see is a copy made for each player, so connect it here.
local buttonBinding = Instance.new("InputBinding")
buttonBinding.Name = "ButtonBinding"
buttonBinding.UIButton = placeButton
buttonBinding.Parent = placeAction

for _, pond in ponds:GetChildren() do
	watchPond(pond)
end
inventory:GetAttributeChangedSignal("Held"):Connect(refreshPrompts)
player:GetAttributeChangedSignal("IsFishing"):Connect(refreshPrompts)

RunService.PreRender:Connect(function()
	refreshPlaceButton()
	for _, entry in shown do
		entry.Fish:step()
	end
end)
