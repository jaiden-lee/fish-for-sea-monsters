--!strict
-- The weather on the right of the screen: its icon, and the time until it comes or goes.
-- Pointing at it shows more about it. On a touch screen, a tap does.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Weather = require(Shared:WaitForChild("Weather"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.WeatherTimer
local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("WeatherGui") :: any
local root = gui:WaitForChild("Root")
local details = root:WaitForChild("Details")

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
	local color = Palette.Mutation[kind.Mutation]
	UiStyle.setIcon(root.Icon, now.Kind)
	-- Grey while it's only on its way.
	root.Icon.ImageColor3 = if now.IsOn then Color3.new(1, 1, 1) else Palette.Ui.Fills.Gray.Color
	root.Icon.ImageTransparency = if now.IsOn then 0 else settings.WaitingTransparency
	root.Time.TextColor3 = if now.IsOn then color else Palette.Rarity.Common
	root.Time.TextTransparency = if now.IsOn then 0 else settings.WaitingTransparency
	root.Time.Stroke.Transparency = root.Time.TextTransparency
	UiStyle.fill(details, Palette.Ui.Fills[if now.IsOn then now.Kind else "Panel"])
	details.Title.Text = kind.Name
	details.When.Text = if now.IsOn then "Here now!" else "Coming next"
	local names = { `<font color="#{color:ToHex()}">{kind.Mutation}</font>` }
	for id, look in GameConfig.Mutations do
		if look.Weather == now.Kind then
			table.insert(names, `<font color="#{Palette.Mutation[id]:ToHex()}">{id}</font>`)
		end
	end
	details.Fish.Text = `Catch {table.concat(names, " and ")} fish`
	details.Earns.Text = `They earn x{GameConfig.WeatherMutations[kind.Mutation].Income}`
	if justStarted and gui.Enabled then -- not in the middle of a cutscene
		UiStyle.pop(root, settings.StartPop)
		Sfx.play("Notice")
	end
end

local function setDetails(show: boolean)
	if show ~= details.Visible then
		details.Visible = show
		if show then
			UiStyle.pop(details, settings.DetailsPop)
		end
	end
end

local function isTouch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

root.MouseEnter:Connect(function()
	if not isTouch() then
		setDetails(true)
	end
end)
root.MouseLeave:Connect(function()
	if not isTouch() then
		setDetails(false)
	end
end)

local taps = 0
root.Activated:Connect(function()
	if not isTouch() then
		return
	end
	taps += 1
	local mine = taps
	setDetails(not details.Visible)
	task.wait(settings.TapTime)
	if taps == mine then
		setDetails(false)
	end
end)

-- Right above the My Creatures button, which is in the middle.
local function resize()
	local scale = UiStyle.hudScale()
	UiStyle.size(root, root:GetAttribute("Design").Y * scale)
	root.Position = UDim2.fromScale(root.Position.X.Scale, UiStyle.middle(gui) - settings.AboveButton * scale / gui.AbsoluteSize.Y)
end

local function refreshVisible()
	gui.Enabled = not UiStyle.isExtraHidden()
	setDetails(false)
end

player:GetAttributeChangedSignal("InScene"):Connect(refreshVisible)
player:GetAttributeChangedSignal("InWelcome"):Connect(refreshVisible)
player:GetAttributeChangedSignal("TutorialStep"):Connect(refreshVisible)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()
refreshVisible()
while true do
	refresh()
	task.wait(0.25)
end
