--!strict
-- Shows the anchor station of every pond's owner, and moves its anchor, drum and rope, and the arms of the owner
-- while they pull it. The stations are ReplicatedStorage.AnchorStations, one for each of Anchors in GameConfig.
-- A boost speeds up only that owner's anchor. An anchor waits at
-- the top while its owner isn't training.
--
-- The hole is only a flat black shape. The anchor passes through it into the ground.

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local settings = GameConfig.Training
local ROUND_TIME = settings.DropTime + settings.DeepTime + settings.PullTime + settings.TopTime
-- The rope is made of pieces in two colors so you can see it move. Shorter pieces
-- would seem to run backwards when it's fast.
local PIECE = 3 -- studs
local UP = Vector3.yAxis

local ponds = ReplicatedStorage:WaitForChild("Ponds")
local stations = ReplicatedStorage:WaitForChild("AnchorStations")
local pondModels = Workspace:WaitForChild("Map"):WaitForChild("Ponds")

local folder = Instance.new("Folder")
folder.Name = "TrainingRopes"
folder.Parent = Workspace

-- Rope ----------------------------------------------------------------------

local function newRope(length: number): { Part }
	local pieces = {}
	for index = 1, math.ceil(length / PIECE) + 2 do
		local piece = Instance.new("Part")
		piece.Name = "Rope"
		piece.Anchored = true
		piece.CanCollide = false
		piece.CanQuery = false
		piece.CanTouch = false
		piece.CastShadow = false
		piece.Parent = folder
		table.insert(pieces, piece)
	end
	return pieces
end

-- A better anchor has a thicker rope with fancier colors. amount is 0 for the first and 1 for the last.
local function styleRope(pieces: { Part }, colors: any, amount: number)
	local width = settings.RopeWidth[1] + (settings.RopeWidth[2] - settings.RopeWidth[1]) * amount
	for index, piece in pieces do
		local isFirst = index % 2 == 0
		local size = width * (if isFirst then 1 else 1 + (settings.RopeBeads - 1) * amount)
		piece.Color = if isFirst then colors.Rope else colors.Rope2
		piece.Material = if isFirst and colors.Glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
		piece.Size = Vector3.new(size, size, PIECE)
	end
end

-- Lays the pieces from one point to another. shift slides them toward the end.
local function layRope(pieces: { Part }, from: Vector3, to: Vector3, shift: number)
	local length = (to - from).Magnitude
	local direction = if length > 0 then (to - from).Unit else UP
	local start = shift % (PIECE * 2) - PIECE * 2
	for index, piece in pieces do
		local first = math.max(start + (index - 1) * PIECE, 0)
		local last = math.min(start + index * PIECE, length)
		if last - first > 0.01 then
			piece.Size = Vector3.new(piece.Size.X, piece.Size.Y, last - first)
			local middle = from + direction * (first + last) / 2
			piece.CFrame = CFrame.lookAt(middle, middle + direction, Vector3.xAxis)
			piece.Transparency = 0
		else
			piece.Transparency = 1
		end
	end
end

-- Stations ------------------------------------------------------------------

type Piece = { Part: BasePart, Kind: string, Pivot: CFrame, Offset: CFrame, Axis: Vector3?, Speed: number }
type Lamp = { Part: BasePart, Color: Color3 }
type Station = { Model: Model, Pieces: { Piece }, Lamps: { Lamp } }

local function newStation(id: string, spot: Model): Station
	local model = stations:WaitForChild(id):Clone() :: Model
	model.Name = "Station"
	local stand = (spot:FindFirstChild("StandSpot") :: BasePart).CFrame
	local pieces: { Piece }, lamps: { Lamp } = {}, {}
	for _, part in model:GetChildren() do
		if not part:IsA("BasePart") then
			continue
		end
		local kind = part:GetAttribute("Kind") :: string
		if part.Material == Enum.Material.Neon then
			table.insert(lamps, { Part = part, Color = part.Color })
		end
		if kind == "Body" then
			part.CFrame = stand * part.CFrame
			continue
		end
		local pivot = CFrame.new(part:GetAttribute("Pivot") :: Vector3)
		table.insert(pieces, {
			Part = part,
			Kind = kind,
			Pivot = pivot,
			Offset = pivot:Inverse() * part.CFrame,
			Axis = part:GetAttribute("Axis") :: Vector3?,
			Speed = math.rad(part:GetAttribute("Speed") :: number? or 0),
		})
	end
	model.Parent = spot
	return { Model = model, Pieces = pieces, Lamps = lamps }
end

-- top is where the anchor hangs, seen from stand, and down is how far it is below that. Everything else follows from it, or from the time.
local function moveStation(station: Station, stand: CFrame, top: Vector3, down: number)
	local now = os.clock()
	local sway = math.rad(settings.Sway)
	local swing = CFrame.Angles(math.sin(now * settings.SwaySpeed) * sway * 0.6, 0, math.sin(now * settings.SwaySpeed * 0.8 + 1) * sway)
	local hang = CFrame.new(top - UP * down) * swing
	local parts, frames = {}, {}
	for _, piece in station.Pieces do
		local pivot = piece.Pivot
		if piece.Kind == "Drum" then
			pivot *= CFrame.Angles(0, 0, -down * settings.DrumTurn)
		elseif piece.Kind == "Wheel" then
			pivot *= CFrame.Angles(-down * settings.WheelTurn, 0, 0)
		elseif string.find(piece.Kind, "^Anchor") then
			pivot = hang * CFrame.new(pivot.Position - top)
		end
		if piece.Axis then
			pivot *= CFrame.fromAxisAngle(piece.Axis, now * piece.Speed)
		end
		table.insert(parts, piece.Part)
		table.insert(frames, stand * pivot * piece.Offset)
	end
	Workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	local dim = 1 - settings.GlowDim * (0.5 + 0.5 * math.sin(now * settings.GlowSpeed))
	for _, lamp in station.Lamps do
		local color = lamp.Color
		lamp.Part.Color = Color3.new(color.R * dim, color.G * dim, color.B * dim)
	end
end

-- How far down the anchor is in studs, and how much rope was pulled in this round.
local function anchorAt(clock: number): (number, number)
	local t = clock % ROUND_TIME
	if t < settings.DropTime then
		local alpha = TweenService:GetValue(t / settings.DropTime, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		return settings.Travel * alpha, 0
	end
	t -= settings.DropTime + settings.DeepTime
	if t < 0 then
		return settings.Travel, 0
	end
	-- Pulled up in tugs, one for each hand.
	local alpha = 1 - (1 - math.min(t / settings.PullTime, 1)) ^ settings.PullSlowdown
	local tugs = settings.Travel / settings.PullLength * 2
	local pulled = settings.Travel * (alpha - math.sin(alpha * tugs * math.pi * 2) / (tugs * math.pi * 2) * 0.8)
	return settings.Travel - pulled, pulled
end

-- The sound that belongs to this part of the round, or "".
local function partAt(clock: number): string
	local t = clock % ROUND_TIME
	if t < settings.DropTime then
		return "AnchorDrop"
	end
	t -= settings.DropTime + settings.DeepTime
	return if t >= 0 and t < settings.PullTime then "AnchorPull" else ""
end

-- Arms ----------------------------------------------------------------------

type Arm = { Target: Attachment, Control: IKControl, Offset: number }

local function holdRope(character: Model, grip: BasePart): { Arm }
	local list = {}
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return list
	end
	for index, side in { "Right", "Left" } do
		local hand = character:FindFirstChild(side .. "Hand")
		local upperArm = character:FindFirstChild(side .. "UpperArm")
		if hand and upperArm then
			local target = Instance.new("Attachment")
			target.Name = side .. "HandOnRope"
			target.Parent = grip
			local control = Instance.new("IKControl")
			control.Type = Enum.IKControlType.Position
			control.ChainRoot = upperArm
			control.EndEffector = hand
			control.Target = target
			control.SmoothTime = 0.05
			control.Parent = humanoid
			table.insert(list, { Target = target, Control = control, Offset = (index - 1) / 2 })
		end
	end
	return list
end

local function releaseRope(arms: { Arm })
	for _, arm in arms do
		arm.Control:Destroy()
		arm.Target:Destroy()
	end
	table.clear(arms)
end

-- Each hand pulls the rope down, lets go and reaches back up, while the other one pulls.
local function moveHands(arms: { Arm }, grip: BasePart, ropeStart: Vector3, pulled: number)
	local ropeDown = (grip.Position - ropeStart).Unit
	for _, arm in arms do
		local phase = (pulled / settings.PullLength + arm.Offset) % 1
		local along, away
		if phase < 0.5 then
			along, away = phase * 2, 0
		else
			along, away = 2 - phase * 2, math.sin((phase - 0.5) * math.pi * 2) * 0.5
		end
		arm.Target.WorldPosition = grip.Position
			+ ropeDown * (along - 0.5) * settings.PullLength / 2
			- grip.CFrame.LookVector * away
	end
end

-- Spots ---------------------------------------------------------------------

-- The character of a pond's owner while they train, or nil.
local function trainingOwner(pond: Instance): (Player?, Model?)
	local owner = Players:GetPlayerByUserId(pond:GetAttribute("OwnerId") :: number)
	if owner and owner:GetAttribute("IsTraining") then
		return owner, owner.Character
	end
	return nil, nil
end

local function runSpot(pond: Instance)
	local spot = pondModels:WaitForChild(pond.Name):WaitForChild("TrainingSpot") :: Model
	local pulley = spot:WaitForChild("Pulley") :: BasePart -- the rope goes over this
	local coil = spot:WaitForChild("Coil") :: BasePart -- the top of the drum, where the rope ends
	local grip = spot:WaitForChild("Grip") :: BasePart -- where the player holds the rope
	local zone = spot:WaitForChild("Zone") :: BasePart
	local top = (spot:WaitForChild("AnchorTop") :: BasePart).Position -- where the anchor hangs
	local stand = (spot:WaitForChild("StandSpot") :: BasePart).CFrame

	local hangsAt = stand:PointToObjectSpace(top)
	local anchorSide = pulley.Position + pulley.CFrame.LookVector * pulley.Size.Z / 2
	local playerSide = pulley.Position - pulley.CFrame.LookVector * pulley.Size.Z / 2
	local anchorRope = newRope((anchorSide - top).Magnitude + settings.Travel + PIECE * 2)
	local handRope = newRope(math.max((playerSide - coil.Position).Magnitude, (playerSide - grip.Position).Magnitude) + PIECE * 2)
	local looseRope = newRope((grip.Position - coil.Position).Magnitude + PIECE * 2)

	local station: Station? = nil
	local function showStation()
		local level = pond:GetAttribute("Station") :: number? or 1
		local isNew = station ~= nil
		if station then
			-- A new model takes a moment to show, so the old one stays until then.
			-- Moved a little, or the two would flicker.
			station.Model:TranslateBy(Vector3.one * -0.05)
			task.delay(settings.SwapTime, station.Model.Destroy, station.Model)
		end
		local id = string.gsub(GameConfig.Anchors[level].Name, " ", "")
		station = newStation(id, spot)
		local colors = Palette.Stations[id]
		zone.Color = colors.Pad
		for _, rope in { anchorRope, handRope, looseRope } do
			styleRope(rope, colors, (level - 1) / (#GameConfig.Anchors - 1))
		end
		if isNew and pond:GetAttribute("OwnerId") == Players.LocalPlayer.UserId then
			Vfx.play("CatchRare", stand * Vector3.new(-6, 2, -3), { Scale = settings.NewScale, Color = colors.Rope })
		end
	end
	showStation()
	pond:GetAttributeChangedSignal("Station"):Connect(showStation)

	local puller: Model? = nil -- the character that holds the rope
	local arms: { Arm } = {}
	local clock = 0 -- seconds of animation played since they started
	local lastPart = "" -- of the round, to play each sound once
	local idleAt = 0 -- when it last moved while nobody used it
	local laidFor: Station? = nil -- the ropes hang still for this one, so they don't have to be laid again

	RunService.PreRender:Connect(function(dt)
		local owner, character = trainingOwner(pond)
		if character ~= puller then
			releaseRope(arms)
			puller = character
			clock = 0
			lastPart = ""
			if character then
				arms = holdRope(character, grip)
			end
		end

		local down, pulled = 0, 0
		if owner and character then
			local isBoosted = Workspace:GetServerTimeNow() < (owner:GetAttribute("BoostEnds") :: number? or 0)
			clock += dt * (if isBoosted then settings.Boost.Multiplier else 1)
			if owner == Players.LocalPlayer then
				local part = partAt(clock)
				if part ~= lastPart then
					lastPart = part
					if part ~= "" then
						Sfx.play(part)
					end
				end
			end
			down, pulled = anchorAt(clock)
		elseif laidFor == station then
			local camera = Workspace.CurrentCamera.CFrame
			local away = top - camera.Position
			local now = os.clock()
			if away.Magnitude > settings.IdleDistance or away:Dot(camera.LookVector) < -20 or now - idleAt < settings.IdleEvery then
				return
			end
			idleAt = now
			moveStation(station :: Station, stand, hangsAt, 0)
			return
		end
		laidFor = if character then nil else station

		spot:SetAttribute("Down", down) -- studs, for the camera
		local hang = top - UP * down
		moveStation(station :: Station, stand, hangsAt, down)
		layRope(anchorRope, hang, anchorSide, 0)
		if character then
			layRope(handRope, playerSide, grip.Position, -down)
			layRope(looseRope, grip.Position, coil.Position, -down)
			moveHands(arms, grip, playerSide, pulled)
		else
			layRope(handRope, playerSide, coil.Position, 0)
			layRope(looseRope, grip.Position, grip.Position, 0)
		end
	end)
end

for _, pond in ponds:GetChildren() do
	task.spawn(runSpot, pond)
end
-- Load every station ahead, or a new one stays invisible for a moment.
task.spawn(function()
	ContentProvider:PreloadAsync({ stations })
end)
