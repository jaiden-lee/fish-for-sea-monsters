--!strict
-- Runs fishing for this player: green area, timing meter, cast with luck dice, reveal of the catch.

local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local FishingMath = require(Shared:WaitForChild("FishingMath"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sounds = require(Shared:WaitForChild("Sounds"))
local FishModel = require(Shared:WaitForChild("FishModel"))
local FishTraits = require(Shared:WaitForChild("FishTraits"))
local CoinText = require(Shared:WaitForChild("CoinText"))
local CastCutscene = require(script.Parent:WaitForChild("CastCutscene"))
local CatchShow = require(script.Parent:WaitForChild("CatchShow"))
local CastLaunch = require(script.Parent:WaitForChild("CastLaunch"))
local LuckScene = require(script.Parent:WaitForChild("LuckScene"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local player = Players.LocalPlayer
local castRemote = ReplicatedStorage:WaitForChild("CastLine") :: RemoteFunction
local leaveLayerRemote = ReplicatedStorage:WaitForChild("LeaveLayer") :: RemoteEvent
local hole = Workspace:WaitForChild("Map"):WaitForChild("FishingHole") :: Model
local zones = hole:WaitForChild("CastZones") -- the green area on every dock

local gui = player:WaitForChild("PlayerGui"):WaitForChild("FishingGui") :: any
local minigame = gui:WaitForChild("Minigame")
local meter = minigame:WaitForChild("Meter")
local luckRoll = gui:WaitForChild("LuckRoll")
local cinema = player.PlayerGui:WaitForChild("CinemaGui") :: any
local hud = gui:WaitForChild("DepthHud")
local reveal = cinema:WaitForChild("Reveal")
local flash = player.PlayerGui:WaitForChild("FlashGui"):WaitForChild("Flash") :: Frame -- its own gui, to cover notches too

local inputContext = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("FishingContext") :: InputContext
local throwAction = inputContext:WaitForChild("Throw") :: InputAction
local leaveAction = inputContext:WaitForChild("Leave") :: InputAction

type State = "Idle" | "Aiming" | "Casting" | "Rolling" | "Showing" | "Caught" | "Leaving"

local state: State = "Idle"
local mustStepOff = false -- stops the minigame restarting while the player still stands on the green area
local cutscene: any = nil
local sequence: thread? = nil
local skipped = false -- true after a tap while the dice roll, or during CatchShow
local caughtId: string? = nil
local power = 0
local aimStarted = 0
local chosenRegion = 1 -- picked with the depth stat, in RegionController

local function setFlash(alpha: number)
	flash.BackgroundTransparency = 1 - alpha
	flash.Visible = alpha > 0
end

local function fadeFlash(from: number, to: number, duration: number)
	local elapsed = 0
	while elapsed < duration do
		elapsed += RunService.PreRender:Wait()
		setFlash(from + (to - from) * math.min(elapsed / duration, 1))
	end
end

local function stopFishing()
	if sequence and sequence ~= coroutine.running() then
		task.cancel(sequence)
	end
	sequence = nil
	if cutscene then
		cutscene:destroy()
		cutscene = nil
		leaveLayerRemote:FireServer() -- the server kept the layers loaded for this cast
	end
	minigame.Visible = false
	LuckScene.hide(cinema, luckRoll)
	hud.Visible = false
	reveal.Visible = false
	cinema.Caption.Visible = false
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
	cutscene = CastCutscene.new(character, hole, setFlash)
	hud.Visible = false
	minigame.Visible = true
	chosenRegion = player:GetAttribute("FishingRegion") :: number? or 1
	meter.BackgroundColor3 = GameConfig.Regions[chosenRegion].Water
	minigame.RegionName.Text = GameConfig.Regions[chosenRegion].Name
	inputContext.Enabled = true
	GuiService.TouchControlsEnabled = false
	aimStarted = os.clock()
	state = "Aiming"
	Sfx.play("Aim")
	player:SetAttribute("InScene", true)
end

local function showDepth(depth: number)
	hud.Depth.Text = `{math.floor(depth + 0.5)} m`
	hud.Region.Text = GameConfig.Regions[FishingMath.regionAt(depth)].Name
end

-- Text during CatchShow. No text hides it.
local function showCaption(text: string?)
	local caption = cinema.Caption
	caption.Visible = text ~= nil
	if text then
		caption.Text = text
		UiStyle.pop(caption, 0.3)
	end
end

-- Hides the text around the catch. Its button covers the screen, so a tap still counts.
local function hideLines()
	for _, name in { "FishName", "Rarity", "Money", "FishSize", "Continue" } do
		reveal[name].Visible = false
	end
	reveal.Visible = true
end

-- Fills in the text around the catch, line by line. Returns when a click may close it.
local function showCatch(catch: any, rarity: string, glow: Color3)
	local settings = GameConfig.CatchReveal
	reveal.FishName.RichText = true
	reveal.FishName.Text = FishTraits.richName(catch.FishId, catch.Mutation, catch.Weather, string.upper)
	reveal.FishName.TextColor3 = Palette.Ui.Text
	reveal.Rarity.Text = rarity
	reveal.Rarity.TextColor3 = GameConfig.RarityColors[rarity]
	local lines = { reveal.FishName, reveal.Rarity, reveal.Money, reveal.FishSize }
	CoinText.setRow(reveal.Money, `+{CoinText.format(FishTraits.income(catch.FishId, catch.Size, catch.Mutation, catch.Weather))}/s`)
	reveal.FishSize.Text = string.upper(FishTraits.sizeLabel(catch.Size))

	hideLines()
	Sfx.play(if Sounds.RareCatches[rarity] then "CatchRare" else "Catch")
	UiStyle.burst(reveal.TapArea, "Sparkle", glow, settings.Sparkles)
	for index, line in lines do
		line.Visible = true
		Sfx.play("LinePop", 1, 1 + 0.12 * index) -- each line sounds higher
		if line == reveal.Money then
			Sfx.play("Coins", 0.6)
		end
		UiStyle.pop(line, 0.3)
		task.wait(settings.LineDelay)
	end
	task.wait(settings.ContinueDelay)
	reveal.Continue.Visible = true
end

local function throwLine()
	state = "Casting"
	local thrownPower, thrownRegion = power, chosenRegion
	Sfx.play("Lock")

	sequence = task.spawn(function()
		-- Ask the server right away, so the answer is ready before the bite.
		local answered = false
		local result: any = nil
		task.spawn(function()
			local ok, response = pcall(function()
				return castRemote:InvokeServer(thrownPower, thrownRegion)
			end)
			result = if ok then response else nil
			answered = true
		end)

		task.wait(0.35) -- let the player see where the marker stopped
		minigame.Visible = false
		CastLaunch.throw(cutscene)

		while not answered do
			task.wait()
		end
		-- The dark shape only shows which kind of fish it is. Its size and mutations stay a surprise.
		local shape = result and FishModel.make(result.FishId, FishTraits.NO_MUTATION, 1)
		if not shape then
			warn("The cast was refused, or the fish has no model")
			stopFishing()
			return
		end
		local fish = GameConfig.Fish[result.FishId]
		-- As big as it really is, unless the camera wouldn't have room for that.
		local normal = shape:GetExtentsSize()
		local most = GameConfig.CatchReveal.LongestShare * GameConfig.Regions[FishingMath.regionAt(result.Depth)].Room
		local growth = math.min(FishTraits.modelScale(result.Size), math.max(most / math.max(normal.X, normal.Y, normal.Z), 1))
		local catch = FishModel.make(result.FishId, result.Mutation, growth, result.Weather) :: Model
		task.spawn(function()
			ContentProvider:PreloadAsync({ catch }) -- so its mesh and texture are there in time
		end)

		cutscene:enterWater(result.LayerTops, result.LayerHeight)
		hud.Visible = true
		CastLaunch.plunge(cutscene, result.Depth, showDepth)
		hud.Visible = false

		skipped = false
		state = "Rolling"
		LuckScene.play(cutscene, cinema, luckRoll, shape, result.Depth, result.Rod, result.Dice, function()
			return skipped
		end)
		state = "Casting"
		cutscene:fight(shape, GameConfig.CatchReveal.PullsWater[fish.Rarity] == true)
		LuckScene.finish(cutscene, cinema, luckRoll)

		local mutationColor = FishTraits.mutationColor(result.Mutation)
		local glow = mutationColor or GameConfig.RarityColors[fish.Rarity]
		-- Special catches get their own animation first. The screen is white before and after it.
		local size = catch:GetExtentsSize()
		local shadow = FishModel.make(result.FishId, FishTraits.NO_MUTATION, 1) :: Model
		FishModel.darken(shadow)
		skipped = false
		state = "Showing"
		hideLines()
		local pace = GameConfig.CatchShow.StepSpeed[FishTraits.step(result.FishId) or 0] or 1
		local around = CatchShow.play(cutscene, result.FishId, fish.Rarity, shadow, glow, math.max(size.X, size.Y, size.Z), pace, showCaption, function()
			return skipped
		end)
		state = "Casting"
		cutscene:reveal(catch, growth, fish.Rarity, glow, around, result.Weather)
		showCatch(result, fish.Rarity, glow)
		caughtId = result.Id
		state = "Caught"
	end)
end

-- Back to the surface with the catch in hand. The flash hides the cut.
local function leaveWithCatch()
	state = "Leaving"
	Sfx.play("Click")
	sequence = task.spawn(function()
		fadeFlash(0, 1, GameConfig.Fishing.FlashTime)
		player:SetAttribute("NewCatch", caughtId) -- BackpackController puts it in their hand
		stopFishing()
		Sfx.moment("Surface") -- after stopFishing, which fades out everything that plays
		fadeFlash(1, 0, GameConfig.CatchReveal.ClearTime)
	end)
end

throwAction.Pressed:Connect(function()
	-- The short delay ignores a tap that was already on its way.
	if state == "Aiming" and os.clock() - aimStarted > 0.3 then
		throwLine()
	elseif state == "Rolling" or state == "Showing" then
		skipped = true
	elseif state == "Caught" then
		leaveWithCatch()
	end
end)

leaveAction.Pressed:Connect(function()
	if state == "Aiming" then
		stopFishing()
	elseif state == "Caught" then
		leaveWithCatch()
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
bindButton(throwAction, reveal.TapArea)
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
		local inZone = FishingMath.isInAnyZone(zones, (root :: BasePart).Position, 0)
		if not inZone then
			mustStepOff = false
		elseif not mustStepOff and humanoid.FloorMaterial ~= Enum.Material.Air then
			startAiming()
		end
	elseif state == "Aiming" and root and not FishingMath.isInAnyZone(zones, (root :: BasePart).Position, GameConfig.Fishing.ZoneTolerance) then
		stopFishing() -- a teleport took them away
	elseif state == "Aiming" then
		-- Up and down at a steady speed.
		local phase = ((os.clock() - aimStarted) / GameConfig.Fishing.MeterSweepTime) % 2
		power = if phase <= 1 then phase else 2 - phase
		meter.Marker.Position = UDim2.fromScale(0.5, 1 - power)
		local depth = FishingMath.depthFromPower(power, player:GetAttribute("MaxDepth") :: number, chosenRegion)
		meter.Marker.DepthLabel.Text = `{math.floor(depth + 0.5)} m`
	end
end)

stopFishing()
mustStepOff = false
