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
local PondSigns = require(script.Parent:WaitForChild("PondSigns"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Sight = require(script.Parent:WaitForChild("Sight"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local fishModels = ReplicatedStorage:WaitForChild("FishModels")
local placeRemote = ReplicatedStorage:WaitForChild("PlaceFish") :: RemoteFunction
local inventory = player:WaitForChild("Inventory")

local gui = player:WaitForChild("PlayerGui"):WaitForChild("CollectionGui") :: any
local fishLabel = gui:WaitForChild("FishLabel") :: BillboardGui
local ownerSign = gui:WaitForChild("OwnerSign") :: BillboardGui
local placeHint = gui:WaitForChild("PlaceHint")
local notYours = gui:WaitForChild("NotYours")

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
	-- Its id makes every fish move at a different moment.
	local seed = tonumber(string.sub(fish.Name, 1, 4), 16) or 0
	shown[fish] = PondFish.new(fish, pond, seed, fishLabel, world)
end

local function hideFish(fish: Instance)
	if shown[fish] then
		shown[fish]:destroy()
		shown[fish] = nil
	end
end

local function watchPond(pond: Instance)
	local above = (pond:GetAttribute("Frame") :: CFrame) * Vector3.new(0, GameConfig.Pond.OwnerSignHeight, 0)
	local sign = PondSigns.add(ownerSign, above)
	sign.Avatar.Ring.Color = pond:GetAttribute("OwnerColor") or Palette.Ui.Text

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

-- True when the player is close to a pond with a fish in hand.
local function canReach(pond: Instance): boolean
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root or not heldFish() or player:GetAttribute("InScene") then
		return false
	end
	return PondMath.isInPond(
		pond:GetAttribute("Frame") :: CFrame,
		pond:GetAttribute("Size") :: Vector3,
		(root :: BasePart).Position,
		GameConfig.Pond.PlaceReach
	)
end

-- The player's pond, when they can place a fish in it.
local function pondToPlaceIn(): Instance?
	local pond = MyPond.get()
	return if pond and canReach(pond) then pond else nil
end

-- A pond of someone else, or a free one, that the player is close to with a fish in hand.
local function otherPondInReach(): Instance?
	local mine = MyPond.get()
	for _, pond in ponds:GetChildren() do
		if pond ~= mine and canReach(pond) then
			return pond
		end
	end
	return nil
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
	inputContext.Enabled = pond ~= nil or otherPondInReach() ~= nil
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

local warnings = 0

local function warnNotYours()
	warnings += 1
	local mine = warnings
	Sfx.play("Refuse")
	notYours.Visible = true
	UiStyle.pop(notYours, 0.6)
	task.delay(GameConfig.Pond.WarningTime, function()
		if warnings == mine then
			notYours.Visible = false
		end
	end)
end

local isPlacing = false

local function placeAt(position: Vector2)
	local other = otherPondInReach()
	if other and spotAt(other, position) then
		warnNotYours()
		return
	end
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

local moved: { BasePart } = {}
local frames: { CFrame } = {}
RunService.PreRender:Connect(function()
	refreshPlacing()
	Sight.look()
	table.clear(moved)
	table.clear(frames)
	local clock = os.clock()
	for _, fish in shown do
		fish:step(clock, moved, frames)
	end
	if #moved > 0 then
		Workspace:BulkMoveTo(moved, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
