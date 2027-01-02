--!strict
-- The look and movement that every menu shares: icons, colors, buttons, panels and small effects.
-- .claude/skills/roblox-ui/SKILL.md explains how menus are built. UiEffects moves the buttons.
--
-- With Roblox's Reduce Motion setting nothing tilts, shakes or flies.

local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

type Fill = Palette.Fill

local UiStyle = {}

-- Made by .claude/skills/roblox-ui/scripts/make_ui_art.py
UiStyle.Images = {
	Stud = "rbxassetid://97827022018809",
	Shine = "rbxassetid://96861295732288",
	Rays = "rbxassetid://105448873365866",
	Icons = "rbxassetid://85723889354966",
	MoreIcons = "rbxassetid://116045554816457", -- docs/concept_art/ui/icons-2.png
	WeatherIcons = "rbxassetid://79640750095315", -- docs/concept_art/ui/icons-3.png
}

-- In the order of the icon sheet: 4 in a row, 256 pixels each.
local ICONS = {
	"Coin", "Coins", "Anchor", "Book",
	"Fish", "Clover", "Close", "Hand",
	"DieGold", "DieSilver", "Sparkle", "Bubble",
	"Glow", "Pond", "Bobber", "Shop",
}
local MORE_ICONS = { "Cart", "BlueFish" } -- on the second sheet, the same way
local WEATHER_ICONS = { "Rain", "Wind", "Snow", "Thunder", "Stars" } -- on the third
local ICON_SIZE = 256

local OPEN_TIME = 0.28 -- seconds
local OPEN_FROM = 0.8 -- how big a panel starts
local BLUR = 14 -- of the world behind a big panel
local SCREEN_SHARE = 0.72 -- of the screen height, for a panel as tall as TALLEST
local TALLEST = 580 -- design pixels
local SMALL_SCREEN = 600 -- pixels. Panels fill screens that are shorter than this
local COUNT_TIME = 0.45 -- seconds a number takes to climb

function UiStyle.isCalm(): boolean
	return GuiService.ReducedMotionEnabled
end

function UiStyle.setIcon(image: any, name: string)
	local more, weather = table.find(MORE_ICONS, name), table.find(WEATHER_ICONS, name)
	local index = (more or weather or table.find(ICONS, name) or 1) - 1
	image.Image = if more then UiStyle.Images.MoreIcons elseif weather then UiStyle.Images.WeatherIcons else UiStyle.Images.Icons
	image.ImageRectSize = Vector2.one * ICON_SIZE
	image.ImageRectOffset = Vector2.new(index % 4, index // 4) * ICON_SIZE
end

-- Colors --------------------------------------------------------------------

function UiStyle.fill(object: any, fill: Fill)
	object.BackgroundColor3 = fill.Color
end

-- fill is a name in Palette.Ui.Fills, or a fill.
function UiStyle.paint(button: any, fill: string | Fill)
	local colors: Fill = if type(fill) == "string" then Palette.Ui.Fills[fill] else fill
	UiStyle.fill(button.Face, colors)
	button.Shadow.BackgroundColor3 = colors.Shadow
	-- Dark text on light colors, and outlined white text on the others.
	for _, label in button.Face:GetDescendants() do
		if label:IsA("TextLabel") then
			label.TextColor3 = colors.Text
			label.Stroke.Enabled = not colors.IsLight
		end
	end
end

function UiStyle.setButton(button: any, text: string, fill: string)
	UiStyle.paint(button, fill)
	button.Face.Label.Text = text
end

-- Movement ------------------------------------------------------------------

local function tween(object: Instance, time: number, style: Enum.EasingStyle, goal: { [string]: any }): Tween
	local result = TweenService:Create(object, TweenInfo.new(time, style, Enum.EasingDirection.Out), goal)
	result:Play()
	return result
end
UiStyle.tween = tween

-- object has a UIScale named Pop. It jumps to a size and springs back to 1.
function UiStyle.pop(object: any, from: number)
	if not UiStyle.isCalm() then
		object.Pop.Scale = from
	end
	tween(object.Pop, OPEN_TIME, Enum.EasingStyle.Back, { Scale = 1 })
end

-- "You can't do that": a short shake. button is one with a Face.
function UiStyle.refuse(button: any)
	Sfx.play("Refuse")
	if UiStyle.isCalm() then
		return
	end
	for _, turn in { 5, -5, 3, 0 } do
		tween(button.Face, 0.05, Enum.EasingStyle.Quad, { Rotation = turn }).Completed:Wait()
	end
end

-- Small pictures that fly out of the middle of an object, over everything in its ScreenGui.
function UiStyle.burst(from: GuiObject, icon: string, color: Color3, count: number)
	local gui = from:FindFirstAncestorWhichIsA("ScreenGui")
	if not gui or UiStyle.isCalm() then
		return
	end
	local center = from.AbsolutePosition - gui.AbsolutePosition + from.AbsoluteSize / 2
	local unit = gui.AbsoluteSize.Y
	for index = 1, count do
		local piece = Instance.new("ImageLabel")
		piece.BackgroundTransparency = 1
		piece.AnchorPoint = Vector2.new(0.5, 0.5)
		piece.Size = UDim2.fromScale(1, 1)
		piece.ZIndex = 100
		piece.ImageColor3 = color
		UiStyle.setIcon(piece, icon)
		local shape = Instance.new("UISizeConstraint")
		shape.MaxSize = Vector2.one * unit * (0.045 + 0.04 * math.random())
		shape.Parent = piece
		piece.Position = UDim2.fromScale(center.X / gui.AbsoluteSize.X, center.Y / unit)
		piece.Parent = gui
		local turn = math.pi * 2 * (index + math.random()) / count
		local reach = unit * (0.1 + 0.14 * math.random())
		local goal = center + Vector2.new(math.cos(turn), math.sin(turn)) * reach
		local time = 0.55 + 0.35 * math.random()
		tween(piece, time, Enum.EasingStyle.Quad, {
			Position = UDim2.fromScale(goal.X / gui.AbsoluteSize.X, goal.Y / unit),
			Rotation = math.random(-200, 200),
		})
		-- Stays bright until the end.
		tween(shape, time, Enum.EasingStyle.Linear, { MaxSize = Vector2.zero }).Completed:Once(function()
			piece:Destroy()
		end)
	end
end

-- Coins that fly from a button to the money at the bottom left.
function UiStyle.flyCoins(from: GuiObject, count: number)
	Sfx.play("Coins")
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local stats = playerGui:FindFirstChild("StatsGui") :: any
	local layer = playerGui:FindFirstChild("EffectsGui") :: any
	if not stats or not layer or UiStyle.isCalm() then
		return
	end
	local target: GuiObject = stats.Root.Money.Icon
	local screen = layer.AbsoluteSize
	local function placeOf(object: GuiObject): Vector2
		return object.AbsolutePosition + object.AbsoluteSize / 2 - layer.AbsolutePosition
	end
	local start, goal = placeOf(from), placeOf(target)
	for index = 1, count do
		local coin = layer.CoinTemplate:Clone()
		coin.Name = "Coin"
		coin.Position = UDim2.fromScale(start.X / screen.X, start.Y / screen.Y)
		coin.Visible = true
		coin.Parent = layer
		local out = start + Vector2.new(math.random() - 0.5, math.random() - 0.5) * screen.Y * 0.22
		task.spawn(function()
			tween(coin, 0.22, Enum.EasingStyle.Quad, {
				Position = UDim2.fromScale(out.X / screen.X, out.Y / screen.Y),
			}).Completed:Wait()
			task.wait(0.03 * index)
			local fly = TweenService:Create(
				coin,
				TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
				{ Position = UDim2.fromScale(goal.X / screen.X, goal.Y / screen.Y), Rotation = 180 }
			)
			fly:Play()
			fly.Completed:Wait()
			coin:Destroy()
			UiStyle.pop(target, 1.3)
		end)
	end
end

-- Returns a function that makes a number climb to a new value, instead of jumping there.
function UiStyle.counter(show: (number) -> ()): (number) -> ()
	local value: number? = nil
	local version = 0
	return function(goal: number)
		version += 1
		local mine = version
		local from = value
		if not from or UiStyle.isCalm() then
			value = goal
			show(goal)
			return
		end
		task.spawn(function()
			local started = os.clock()
			repeat
				local alpha = math.min((os.clock() - started) / COUNT_TIME, 1)
				local now = from + (goal - from) * TweenService:GetValue(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
				value = now
				show(now)
				task.wait()
			until alpha >= 1 or version ~= mine
			if version == mine then
				value = goal
				show(goal)
			end
		end)
	end
end

-- Panels --------------------------------------------------------------------

-- Gives an object a height in pixels, written as Scale. Its Design attribute is the size it
-- was drawn at, so it keeps that shape.
function UiStyle.size(object: any, height: number)
	local design: Vector2 = object:GetAttribute("Design")
	local parent: Vector2 = object.Parent.AbsoluteSize
	object.Size = UDim2.fromScale(height * design.X / design.Y / parent.X, height / parent.Y)
end

-- Fishing, training and the Welcome back message have the screen for themselves.
function UiStyle.isHudHidden(): boolean
	local player = Players.LocalPlayer
	return player:GetAttribute("InScene") == true or player:GetAttribute("InWelcome") == true
end

-- The same, but also during the tutorial. For everything a new player doesn't need yet, so the next step is easy to see.
function UiStyle.isExtraHidden(): boolean
	return UiStyle.isHudHidden() or Players.LocalPlayer:GetAttribute("TutorialStep") ~= ""
end

-- How big everything around the edge of the screen is, compared to its design. It's the same for all of them.
function UiStyle.hudScale(): number
	local settings = GameConfig.Hud
	local share = (Workspace.CurrentCamera :: Camera).ViewportSize / settings.FullSizeScreen
	return math.clamp(math.min(share.X, share.Y), settings.MinScale, settings.MaxScale)
end

-- Where the middle of the whole screen is, as a share of the height of a ScreenGui that starts below the top bar.
function UiStyle.middle(gui: ScreenGui): number
	local topBar = GuiService:GetGuiInset().Y
	local middle = (Workspace.CurrentCamera :: Camera).ViewportSize.Y / 2 - topBar
	return (middle - gui.AbsolutePosition.Y) / gui.AbsoluteSize.Y
end

-- Makes a panel as big as fits.
function UiStyle.fit(gui: ScreenGui)
	local panel = (gui :: any).Panel
	local design: Vector2 = panel:GetAttribute("Design")
	local screen = gui.AbsoluteSize
	local height = if screen.Y < SMALL_SCREEN
		then math.min(0.96 * screen.Y, design.Y)
		else SCREEN_SHARE * screen.Y * design.Y / TALLEST
	UiStyle.size(panel, math.min(height, screen.X * 0.95 * design.Y / design.X))
end

local blur: BlurEffect? = nil
local openGuis: { [ScreenGui]: boolean } = {}

local function refreshBlur()
	if not blur then
		local new = Instance.new("BlurEffect")
		new.Name = "MenuBlur"
		new.Size = 0
		new.Parent = Lighting
		blur = new
	end
	tween(blur :: BlurEffect, 0.2, Enum.EasingStyle.Quad, { Size = if next(openGuis) then BLUR else 0 })
end

-- Shows or hides a gui with a Panel in the middle of the screen.
function UiStyle.setOpen(gui: ScreenGui, open: boolean)
	if (openGuis[gui] == true) == open then
		return
	end
	openGuis[gui] = if open then true else nil
	gui.Enabled = open
	Sfx.play(if open then "Open" else "Close")
	if open then
		UiStyle.fit(gui)
		UiStyle.pop((gui :: any).Panel, OPEN_FROM)
	end
	refreshBlur()
end

function UiStyle.isOpen(gui: ScreenGui): boolean
	return openGuis[gui] == true
end

function UiStyle.isAnyOpen(): boolean
	return next(openGuis) ~= nil
end

return UiStyle
