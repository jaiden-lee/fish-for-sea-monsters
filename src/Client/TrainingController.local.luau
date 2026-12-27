--!strict
-- Runs training for this player: stepping on their own pond's spot, the fixed camera, and
-- the screen with the depth bar, the x2 button and Leave. TrainingAnchor moves the anchor.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CoinText = require(Shared:WaitForChild("CoinText"))
local FishingMath = require(Shared:WaitForChild("FishingMath"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Training
local CAMERA_STEP = "TrainingCamera"

local player = Players.LocalPlayer
local trainRemote = ReplicatedStorage:WaitForChild("Train") :: RemoteEvent
local boostRemote = ReplicatedStorage:WaitForChild("TakeBoost") :: RemoteEvent

local gui = player:WaitForChild("PlayerGui"):WaitForChild("TrainingGui") :: any
local bar = gui:WaitForChild("Bar")
local boostButton = gui:WaitForChild("Boost")
local boostSpots = gui:WaitForChild("BoostSpots"):GetChildren()

local inputContext = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("TrainingContext") :: InputContext
local boostAction = inputContext:WaitForChild("Boost") :: InputAction
local leaveAction = inputContext:WaitForChild("Leave") :: InputAction

local isTraining = false
local mustStepOff = false -- stops training restarting while the player still stands on the spot
local askedAt = 0
local heldRoot: BasePart? = nil
local shownDepth = 0

-- Screen --------------------------------------------------------------------

local function depthNow(): number
	return player:GetAttribute("MaxDepth") :: number? or 0
end

-- The bar counts training, not meters, because every region needs much more of it.
local function showDepth()
	local index, progress = FishingMath.regionProgress(depthNow())
	local needed = GameConfig.Regions[index].TrainingNeeded
	local nextRegion = GameConfig.Regions[index + 1]
	-- The last region ends at the deepest anyone can go.
	local isDone = not nextRegion and progress >= 1
	if nextRegion then
		local color = nextRegion.Water:Lerp(Palette.Ui.Text, 0.35) -- lighter, so deep water colors stay readable
		gui.Title.Text = `NEXT: <font color="#{color:ToHex()}">{string.upper(nextRegion.Name)}</font>`
	else
		gui.Title.Text = if isDone then "MAX DEPTH" else "NEXT: THE BOTTOM"
	end
	-- The tiny extra makes up for rounding, or 13 could show as 12.
	bar.Amount.Text = if isDone
		then `{CoinText.format(GameConfig.Fishing.MaxDepth)} m`
		else `{CoinText.format(progress * needed + 0.001)} / {CoinText.format(needed)}`
	bar.Level.Size = UDim2.fromScale(progress, 1)
end

local function floatGain(training: number)
	local gain = gui.GainTemplate:Clone()
	gain.Name = "Gain"
	gain.Label.Text = `+{CoinText.format(training)}`
	gain.Visible = true
	gain.Parent = gui
	local info = TweenInfo.new(settings.GainFloatTime, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	local rise = TweenInfo.new(settings.GainFloatTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(gain, rise, { Position = gain.Position - UDim2.fromScale(0, 0.12) }):Play()
	TweenService:Create(gain.Icon, info, { ImageTransparency = 1 }):Play()
	TweenService:Create(gain.Label.Stroke, info, { Transparency = 1 }):Play()
	local fade = TweenService:Create(gain.Label, info, { TextTransparency = 1 })
	fade.Completed:Once(function()
		gain:Destroy()
	end)
	fade:Play()
end

local function showBoostButton()
	local isOffered = isTraining and player:GetAttribute("BoostOffered") == true
	if isOffered and not boostButton.Visible then
		boostButton.Position = boostSpots[math.random(#boostSpots)].Position
		Sfx.play("BoostShow")
	end
	boostButton.Visible = isOffered
end

-- Start and stop ------------------------------------------------------------

local function stopTraining()
	if not isTraining then
		return
	end
	isTraining = false
	mustStepOff = true
	gui.Enabled = false
	inputContext.Enabled = false
	GuiService.TouchControlsEnabled = true
	RunService:UnbindFromRenderStep(CAMERA_STEP)
	Workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	if heldRoot then
		heldRoot.Anchored = false
		heldRoot = nil
	end
	showBoostButton()
	player:SetAttribute("InScene", false)
end

local function startTraining()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local spot = MyPond.trainingSpot() :: any
	if isTraining or not spot or not character or not root or not root:IsA("BasePart") then
		return
	end
	isTraining = true
	local standSpot: BasePart = spot.StandSpot
	local cameraSpot: BasePart = spot.CameraSpot -- move this part to change the view
	local anchor: Model = spot.Anchor

	-- Face the anchor and hold still.
	root.CFrame = standSpot.CFrame.Rotation
		+ Vector3.new(standSpot.Position.X, root.Position.Y, standSpot.Position.Z)
	root.Anchored = true
	heldRoot = root
	-- A character that is held still keeps its walk animation, so stop it.
	local animator = character:FindFirstChildWhichIsA("Animator", true)
	if animator then
		for _, track in animator:GetPlayingAnimationTracks() do
			track:Stop(0.15)
		end
	end

	local camera = Workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	RunService:BindToRenderStep(CAMERA_STEP, Enum.RenderPriority.Camera.Value + 1, function(dt)
		-- Look down after the anchor.
		local deep = (anchor:GetAttribute("Down") :: number? or 0) / settings.Travel
		local goal = cameraSpot.CFrame
			* CFrame.new(0, 0, -settings.CameraLean * deep)
			* CFrame.Angles(-math.rad(settings.CameraDip) * deep, 0, 0)
		camera.CFrame = camera.CFrame:Lerp(goal, 1 - math.exp(-settings.CameraSpeed * dt))
	end)

	shownDepth = depthNow()
	showDepth()
	gui.Enabled = true
	inputContext.Enabled = true
	GuiService.TouchControlsEnabled = false
	showBoostButton()
	player:SetAttribute("InScene", true)
end

local function leave()
	if isTraining then
		trainRemote:FireServer(false)
		stopTraining()
	end
end

local function takeBoost()
	if boostButton.Visible then
		Sfx.play("BoostTake")
		UiStyle.burst(boostButton, "Sparkle", Palette.Ui.Fills.Gold.Color, 12)
		boostButton.Visible = false
		boostRemote:FireServer()
	end
end

leaveAction.Pressed:Connect(leave)
boostAction.Pressed:Connect(takeBoost)
gui.Leave.Activated:Connect(leave)
boostButton.Activated:Connect(takeBoost)
player.CharacterRemoving:Connect(leave)

player:GetAttributeChangedSignal("IsTraining"):Connect(function()
	if player:GetAttribute("IsTraining") then
		startTraining()
	else
		stopTraining() -- the server ended it
	end
end)
player:GetAttributeChangedSignal("BoostOffered"):Connect(showBoostButton)
player:GetAttributeChangedSignal("MaxDepth"):Connect(function()
	local depth = depthNow()
	if isTraining and depth > shownDepth then
		Sfx.play("Gain")
		floatGain(math.round(FishingMath.trainingAt(depth) - FishingMath.trainingAt(shownDepth)))
		showDepth()
	end
	shownDepth = depth
end)

RunService.PreRender:Connect(function()
	if isTraining then
		local left = (player:GetAttribute("BoostEnds") :: number? or 0) - Workspace:GetServerTimeNow()
		gui.BoostTime.Visible = left > 0
		gui.BoostTime.Text = `x{settings.Boost.Multiplier} for {math.ceil(left)}s`
		return
	end

	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return
	end
	local spot = MyPond.trainingSpot()
	local zone = spot and spot:FindFirstChild("Zone")
	if not zone or not zone:IsA("BasePart") or not FishingMath.isInZone(zone, root.Position, 0) then
		mustStepOff = false
	elseif
		not mustStepOff
		and humanoid.FloorMaterial ~= Enum.Material.Air
		and player:GetAttribute("Doubloons") -- nil while their save is loading
		and os.clock() - askedAt > 1
	then
		askedAt = os.clock()
		trainRemote:FireServer(true)
	end
end)

boostButton.Face.Multiplier.Text = `x{settings.Boost.Multiplier}`
