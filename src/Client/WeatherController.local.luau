--!strict
-- The weather timer under the buttons at the top: which weather comes next and when, or how long this one stays.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Weather = require(Shared:WaitForChild("Weather"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.WeatherTimer
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local gui = playerGui:WaitForChild("WeatherGui") :: any
local root = gui:WaitForChild("Root")
local buttons = playerGui:WaitForChild("TravelGui"):WaitForChild("Root") :: GuiObject

local shownKind = ""
local shownOn: boolean? = nil

local function refresh()
	local now = Weather.now()
	local kind = GameConfig.Weather.Kinds[now.Kind]
	local left = math.max(math.ceil((if now.IsOn then now.EndsAt else now.StartsAt) - Weather.time()), 0)
	root.Time.Text = string.format("%d:%02d", left // 60, left % 60)
	if now.Kind == shownKind and now.IsOn == shownOn then
		return
	end
	local justStarted = now.IsOn and shownOn == false
	shownKind, shownOn = now.Kind, now.IsOn
	UiStyle.setIcon(root.Icon, now.Kind)
	UiStyle.fill(root, Palette.Ui.Fills[if now.IsOn then now.Kind else "Panel"])
	root.Title.Text = if now.IsOn then `{kind.Name}!` else kind.Name
	root.Small.Text = if now.IsOn then `{kind.Mutation} fish x{GameConfig.WeatherMutations[kind.Mutation].Income}` else "starts in"
	if justStarted then
		UiStyle.pop(root, settings.StartPop)
		Sfx.play("Notice")
	end
end

-- Right below the Plot and Market buttons, whatever size those are.
local function resize()
	local screen = gui.AbsoluteSize
	local scale = math.clamp(screen.Y / settings.FullSizeScreenHeight, settings.MinScale, 1.4)
	UiStyle.size(root, root:GetAttribute("Design").Y * scale)
	local top = buttons.AbsolutePosition.Y + buttons.AbsoluteSize.Y - gui.AbsolutePosition.Y
	root.Position = UDim2.fromScale(0.5, top / screen.Y + settings.Gap)
end

local function refreshVisible()
	gui.Enabled = not player:GetAttribute("InScene")
end

player:GetAttributeChangedSignal("InScene"):Connect(refreshVisible)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
buttons:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
buttons:GetPropertyChangedSignal("AbsolutePosition"):Connect(resize)
resize()
refreshVisible()
while true do
	refresh()
	task.wait(0.25)
end
