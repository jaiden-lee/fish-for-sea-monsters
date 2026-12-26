--!strict
-- Shows the fish and the owner of every pond, and lets this player click or tap
-- anywhere in their own pond to place the fish they hold.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local FishModel = require(Shared:WaitForChild("FishModel"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local PondMath = require(Shared:WaitForChild("PondMath"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))
local PondFish = require(script.Parent:WaitForChild("PondFish"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local fishModels = ReplicatedStorage:WaitForChild("FishModels")
local placeRemote = ReplicatedStorage:WaitForChild("PlaceFish") :: RemoteFunction
local inventory = player:WaitForChild("Inventory")

local gui = player:WaitForChild("PlayerGui"):WaitForChild("CollectionGui") :: any
local fishLabel = gui:WaitForChild("FishLabel") :: BillboardGui
local ownerSign = gui:WaitForChild("OwnerSign") :: BillboardGui
local placeHint = gui:WaitForChild("PlaceHint")

local inputContext = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("PondContext") :: InputContext
local placeAction = inputContext:WaitForChild("Place") :: InputAction

local world = Instance.new("Folder")
world.Name = "PondFish"
world.Parent = Workspace

local shown: { [Instance]: PondFish.PondFish } = {}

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

local function showFish(pond: Instance, fish: Instance)
	local home = pond:GetAttribute("Frame") :: CFrame
		* CFrame.new(fish:GetAttribute("X") :: number, 0, fish:GetAttribute("Z") :: number)
	-- Its id makes every fish move at a different moment.
	local seed = tonumber(string.sub(fish.Name, 1, 4), 16) or 0
	shown[fish] = PondFish.new(fish, home, seed, fishLabel, world)
end

local function hideFish(fish: Instance)
	if shown[fish] then
		shown[fish]:destroy()
		shown[fish] = nil
	end
end

local function watchPond(pond: Instance)
	local size = pond:GetAttribute("Size") :: Vector3
	local above = CFrame.new(-GameConfig.Pond.OwnerSignSide, GameConfig.Pond.OwnerSignHeight, -size.Z / 2) -- next to the entrance
	local anchor = newAnchor("SignAnchor", (pond:GetAttribute("Frame") :: CFrame * above).Position)

	local sign = ownerSign:Clone() :: any
	sign.Avatar.Ring.Color = pond:GetAttribute("OwnerColor") or Palette.Ui.Text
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
	end
	local function refreshEarning()
		CoinText.setRow(sign.Money, `{CoinText.format(pond:GetAttribute("Earning") :: number)}/s`)
	end

	pond:GetAttributeChangedSignal("OwnerId"):Connect(refreshOwner)
	pond:GetAttributeChangedSignal("Earning"):Connect(refreshEarning)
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

-- Placing -------------------------------------------------------------------

-- The circle that shows where the fish will go. It's a cylinder on its side.
local marker = newAnchor("PlaceMarker", Vector3.zero) :: Part
marker.Shape = Enum.PartType.Cylinder
marker.Color = Palette.Player.Orange
marker.Material = Enum.Material.SmoothPlastic
marker.CastShadow = false
local markerLabel = fishLabel:Clone() :: any
markerLabel.StudsOffsetWorldSpace = Vector3.new(4, 0, 0) -- X points up on the marker
markerLabel.Adornee = marker
markerLabel.Enabled = false
markerLabel.Parent = marker
local markerFish: Instance? = nil

-- The fish in the player's hand, or nil when it isn't a fish.
local function heldFish(): Instance?
	return inventory:FindFirstChild(inventory:GetAttribute("Held") :: string)
end

-- The player's pond, when they are close to it with a fish in hand.
local function pondToPlaceIn(): Instance?
	local pond = MyPond.get()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not pond or not root or not heldFish() or player:GetAttribute("InScene") then
		return nil
	end
	local isClose = PondMath.isInPond(
		pond:GetAttribute("Frame") :: CFrame,
		pond:GetAttribute("Size") :: Vector3,
		(root :: BasePart).Position,
		GameConfig.Pond.PlaceReach
	)
	return if isClose then pond else nil
end

-- The spot in the pond under a position on the screen, or nil when that isn't in the pond.
local function spotAt(pond: Instance, position: Vector2): (number?, number?)
	local frame = pond:GetAttribute("Frame") :: CFrame
	local size = pond:GetAttribute("Size") :: Vector3
	local ray = (Workspace.CurrentCamera :: Camera):ViewportPointToRay(position.X, position.Y)
	local distance = (frame.Position.Y - ray.Origin.Y) / ray.Direction.Y
	if distance ~= distance or distance <= 0 or distance == math.huge then
		return nil, nil -- looking up or level
	end
	local offset = frame:PointToObjectSpace(ray.Origin + ray.Direction * distance)
	if not PondMath.isInWater(size, offset.X, offset.Z) then
		return nil, nil
	end
	return PondMath.clampSpot(size, offset.X, offset.Z)
end

-- Where a mouse or gamepad points. A finger only points while it taps.
local function pointer(): Vector2?
	if UserInputService.PreferredInput == Enum.PreferredInput.Touch then
		return nil
	elseif UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		return (Workspace.CurrentCamera :: Camera).ViewportSize / 2
	end
	return UserInputService:GetMouseLocation()
end

local function hintText(pond: Instance): string
	if MyPond.isFull(pond) then
		return `Your pond is full ({MyPond.countText(pond)})`
	elseif UserInputService.PreferredInput == Enum.PreferredInput.Touch then
		return "Tap your pond to place"
	elseif UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		return "Press X to place"
	end
	return "Click your pond to place"
end

local function refreshPlacing()
	local pond = pondToPlaceIn()
	local isFull = pond ~= nil and MyPond.isFull(pond)
	inputContext.Enabled = pond ~= nil
	placeHint.Visible = pond ~= nil and not player:GetAttribute("BackpackOpen")
	if pond then
		placeHint.Text = hintText(pond)
	end

	local position = pointer()
	local x, z = nil, nil
	if pond and position and not isFull then
		x, z = spotAt(pond, position)
	end
	marker.Transparency = if x then GameConfig.Pond.MarkerTransparency else 1
	markerLabel.Enabled = x ~= nil
	if not pond or not x or not z then
		return
	end
	local fish = heldFish() :: Instance
	if fish ~= markerFish then
		markerFish = fish
		local fishId, fishSize = FishTraits.of(fish)
		local size = (fishModels:WaitForChild(fishId) :: Model):GetExtentsSize()
			* FishModel.pondScale(fishId, fishSize)
		local width = math.max(size.X, size.Z)
		marker.Size = Vector3.new(0.2, width, width)
		PondFish.setLabel(markerLabel, fish)
	end
	marker.CFrame = pond:GetAttribute("Frame") :: CFrame * CFrame.new(x, 0.1, z) * CFrame.Angles(0, 0, math.pi / 2)
end

local isPlacing = false

local function placeAt(position: Vector2)
	local pond = pondToPlaceIn()
	if isPlacing or not pond or MyPond.isFull(pond) then
		return
	end
	local x, z = spotAt(pond, position)
	if x and z then
		isPlacing = true
		pcall(function()
			if placeRemote:InvokeServer(x, z) then
				Sfx.play("Place")
			end
		end)
		isPlacing = false
	end
end

UserInputService.InputBegan:Connect(function(input, isProcessed)
	if input.UserInputType == Enum.UserInputType.MouseButton1 and not isProcessed then
		placeAt(UserInputService:GetMouseLocation())
	end
end)
-- Only quick taps, so moving the camera doesn't place anything.
UserInputService.TouchTapInWorld:Connect(function(position, isProcessed)
	if not isProcessed then
		placeAt(position)
	end
end)
placeAction.Pressed:Connect(function()
	local position = pointer()
	if position then
		placeAt(position)
	end
end)

for _, pond in ponds:GetChildren() do
	watchPond(pond)
end

RunService.PreRender:Connect(function()
	refreshPlacing()
	for _, fish in shown do
		fish:step()
	end
end)
