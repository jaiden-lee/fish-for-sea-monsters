--!strict
-- Runs fishing for this player: green area, timing meter, cast with luck dice, catch card.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local FishingMath = require(Shared:WaitForChild("FishingMath"))
local Palette = require(Shared:WaitForChild("Palette"))
local FishModel = require(Shared:WaitForChild("FishModel"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local CastCutscene = require(script.Parent:WaitForChild("CastCutscene"))
local LuckScene = require(script.Parent:WaitForChild("LuckScene"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local player = Players.LocalPlayer
local castRemote = ReplicatedStorage:WaitForChild("CastLine") :: RemoteFunction
local hole = Workspace:WaitForChild("Map"):WaitForChild("FishingHole") :: Model
local zone = hole:WaitForChild("CastZone") :: BasePart

local gui = player:WaitForChild("PlayerGui"):WaitForChild("FishingGui") :: any
local minigame = gui:WaitForChild("Minigame")
local meter = minigame:WaitForChild("Meter")
local luckRoll = gui:WaitForChild("LuckRoll")
local cinema = player.PlayerGui:WaitForChild("CinemaGui") :: any
local hud = gui:WaitForChild("DepthHud")
local card = gui:WaitForChild("CatchCard")
local flash = gui:WaitForChild("Flash")
local nameColor: Color3 = card:WaitForChild("FishName").TextColor3

local inputContext = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("FishingContext") :: InputContext
local throwAction = inputContext:WaitForChild("Throw") :: InputAction
local leaveAction = inputContext:WaitForChild("Leave") :: InputAction

type State = "Idle" | "Aiming" | "Casting" | "Rolling" | "Caught"

local state: State = "Idle"
local mustStepOff = false -- stops the minigame restarting while the player still stands on the green area
local cutscene: any = nil
local sequence: thread? = nil
local skipped = false -- true after a tap while the dice roll
local power = 0
local aimStarted = 0

local function setFlash(alpha: number)
	flash.BackgroundTransparency = 1 - alpha
	flash.Visible = alpha > 0
end

local function stopFishing()
	if sequence and sequence ~= coroutine.running() then
		task.cancel(sequence)
	end
	sequence = nil
	if cutscene then
		cutscene:destroy()
		cutscene = nil
	end
	minigame.Visible = false
	LuckScene.hide(cinema, luckRoll)
	hud.Visible = false
	card.Visible = false
	setFlash(0)
	inputContext.Enabled = false
	GuiService.TouchControlsEnabled = true
	mustStepOff = true
	state = "Idle"
	player:SetAttribute("InScene", false) -- the hotbar and pond prompts hide while this is true
end

local function startAiming()
	local character = player.Character
	if not character then
		return
	end
	if cutscene then
		cutscene:destroy()
	end
	cutscene = CastCutscene.new(character, zone, hole, setFlash)
	card.Visible = false
	hud.Visible = false
	minigame.Visible = true
	inputContext.Enabled = true
	GuiService.TouchControlsEnabled = false
	aimStarted = os.clock()
	state = "Aiming"
	player:SetAttribute("InScene", true)
end

local function showDepth(depth: number)
	hud.Depth.Text = `{math.floor(depth + 0.5)} m`
	hud.Region.Text = GameConfig.Regions[FishingMath.regionAt(depth)].Name
end

local function throwLine()
	state = "Casting"
	local thrownPower = power

	sequence = task.spawn(function()
		-- Ask the server right away, so the answer is ready before the bite.
		local answered = false
		local result: any = nil
		task.spawn(function()
			local ok, response = pcall(function()
				return castRemote:InvokeServer(thrownPower)
			end)
			result = if ok then response else nil
			answered = true
		end)

		task.wait(0.35) -- let the player see where the marker stopped
		minigame.Visible = false
		cutscene:throw()

		while not answered do
			task.wait()
		end
		-- The dark shape only shows which kind of fish it is. Its size and mutation stay a surprise.
		local shape = result and FishModel.make(result.FishId, FishTraits.NO_MUTATION, 1)
		if not shape then
			warn("The cast was refused, or the fish has no model")
			stopFishing()
			return
		end
		local fish = GameConfig.Fish[result.FishId]

		showDepth(0)
		hud.Visible = true
		cutscene:sink(result.Depth, showDepth)
		hud.Visible = false

		skipped = false
		state = "Rolling"
		LuckScene.play(cutscene, cinema, luckRoll, shape, result.Rod, result.Dice, function()
			return skipped
		end)
		state = "Casting"
		cutscene:reel(shape)
		LuckScene.finish(cutscene, cinema, luckRoll)

		local growth = FishTraits.modelScale(result.Size)
		cutscene:reveal(FishModel.make(result.FishId, result.Mutation, growth), growth)
		card.FishName.Text = FishTraits.fullName(result.FishId, result.Mutation)
		card.FishName.TextColor3 = FishTraits.mutationColor(result.Mutation) or nameColor
		card.Details.Label.Text = `{FishTraits.details(result.FishId, result.Size)}, caught at {math.floor(result.Depth + 0.5)} m`
		UiStyle.fill(card.Details, Palette.Ui.Rarity[fish.Rarity])
		card.Visible = true
		UiStyle.pop(card.FishName, 0.3)
		UiStyle.burst(card.FishName, "Sparkle", GameConfig.RarityColors[fish.Rarity], 16)
		state = "Caught"
	end)
end

throwAction.Pressed:Connect(function()
	-- The short delay ignores a tap that was already on its way.
	if state == "Aiming" and os.clock() - aimStarted > 0.3 then
		throwLine()
	elseif state == "Rolling" then
		skipped = true
	elseif state == "Caught" then
		startAiming()
	end
end)

leaveAction.Pressed:Connect(function()
	if state == "Aiming" or state == "Caught" then
		stopFishing()
	end
end)

card.FishAgain.Activated:Connect(function()
	if state == "Caught" then
		startAiming()
	end
end)
card.Leave.Activated:Connect(function()
	if state == "Caught" then
		stopFishing()
	end
end)

-- The buttons that players see are copies made for each player, so connect them here.
local function bindButton(action: InputAction, button: GuiButton)
	local binding = Instance.new("InputBinding")
	binding.Name = "ButtonBinding"
	binding.UIButton = button
	binding.Parent = action
end
bindButton(throwAction, minigame.TapArea)
bindButton(throwAction, luckRoll.TapArea)
bindButton(leaveAction, minigame.Leave)

player.CharacterRemoving:Connect(stopFishing)

RunService.PreRender:Connect(function()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	if state ~= "Idle" and (not humanoid or humanoid.Health <= 0) then
		stopFishing()
		return
	end

	if state == "Idle" then
		if not root or not humanoid or humanoid.Health <= 0 then
			return
		end
		if not player:GetAttribute("Doubloons") then
			return -- their save is still loading, and the server refuses casts until then
		end
		local inZone = FishingMath.isInZone(zone, (root :: BasePart).Position, 0)
		if not inZone then
			mustStepOff = false
		elseif not mustStepOff and humanoid.FloorMaterial ~= Enum.Material.Air then
			startAiming()
		end
	elseif state == "Aiming" then
		-- Up and down at a steady speed.
		local phase = ((os.clock() - aimStarted) / GameConfig.Fishing.MeterSweepTime) % 2
		power = if phase <= 1 then phase else 2 - phase
		meter.Marker.Position = UDim2.fromScale(0.5, 1 - power)
		meter.Marker.DepthLabel.Text = `{math.floor(FishingMath.depthFromPower(power, player:GetAttribute("MaxDepth") :: number) + 0.5)} m`
	end
end)

stopFishing()
mustStepOff = false
