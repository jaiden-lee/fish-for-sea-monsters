--!strict
-- The Plot and Shop buttons at the top of the screen. TravelService moves the player.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local MyPond = require(script.Parent:WaitForChild("MyPond"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local UiStyle = require(script.Parent:WaitForChild("UiStyle"))

local settings = GameConfig.Travel
local player = Players.LocalPlayer
local ponds = ReplicatedStorage:WaitForChild("Ponds")
local travelRemote = ReplicatedStorage:WaitForChild("Travel") :: RemoteFunction
local gui = player:WaitForChild("PlayerGui"):WaitForChild("TravelGui") :: any
local root = gui:WaitForChild("Root")
local plotButton = root:WaitForChild("Plot")
local shopButton = root:WaitForChild("Shop")

local isTravelling = false

-- Puts the camera behind the player, a little higher, looking the same way.
local function look(place: CFrame)
	local stop = os.clock() + settings.ArriveTime
	repeat
		RunService.RenderStepped:Wait()
		local character = player.Character
	until (character and (character:GetPivot().Position - place.Position).Magnitude < settings.ArriveDistance) or os.clock() > stop
	RunService.RenderStepped:Wait()
	local camera = Workspace.CurrentCamera
	if camera and camera.CameraType == Enum.CameraType.Custom then
		-- On phones Roblox's camera ignores a new CFrame unless it was off for a moment.
		camera.CameraType = Enum.CameraType.Scriptable
		local focus = camera.Focus.Position
		local direction = (place.LookVector - Vector3.yAxis * 0.3).Unit
		camera.CFrame = CFrame.lookAt(focus - direction * (camera.CFrame.Position - focus).Magnitude, focus)
		RunService.RenderStepped:Wait()
		camera.CameraType = Enum.CameraType.Custom
	end
end

local function travel(button: any, name: string)
	if isTravelling then
		return
	end
	isTravelling = true
	local ok, place = pcall(function()
		return travelRemote:InvokeServer(name)
	end)
	isTravelling = false
	if not ok or not place then
		UiStyle.refuse(button)
		return
	end
	Sfx.play("Travel")
	look(place)
end

local function refresh()
	root.Visible = not player:GetAttribute("InScene")
	-- Grey while they wait for a free pond.
	UiStyle.paint(plotButton, if MyPond.get() then "Orange" else "Gray")
end

local function resize()
	local scale = math.clamp(gui.AbsoluteSize.Y / settings.FullSizeScreenHeight, settings.MinScale, 1.4)
	UiStyle.size(root, root:GetAttribute("Design").Y * scale)
end

plotButton.Activated:Connect(function()
	travel(plotButton, "Plot")
end)
shopButton.Activated:Connect(function()
	travel(shopButton, "Shop")
end)
player:GetAttributeChangedSignal("InScene"):Connect(refresh)
for _, pond in ponds:GetChildren() do
	pond:GetAttributeChangedSignal("OwnerId"):Connect(refresh)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()
refresh()
