-- Shows one effect at five moments next to each other, over and over, so a single screenshot shows how it plays.
-- Run it with execute_luau on the Client of a playtest, then use screen_capture. Run it again for another effect.
local NAME, SCALE, COLOR = "CastSplash", 1, Color3.fromHex("#FFC233")
local PERIOD, GAP = 1, 34 -- seconds between two plays, and studs between two copies
local CENTER, DARK = Vector3.new(0, 400, 0), true -- up in the sky. DARK puts a deep blue wall behind it

local Vfx = require(game.Players.LocalPlayer.PlayerScripts.Client.Vfx)
local run = (_G.VfxPreview or 0) + 1
_G.VfxPreview = run
local old = workspace:FindFirstChild("VfxPreview")
if old then
	old:Destroy()
end
local folder = Instance.new("Folder")
folder.Name = "VfxPreview"
folder.Parent = workspace
if DARK then
	local wall = Instance.new("Part")
	wall.Size, wall.CFrame = Vector3.new(GAP * 12, GAP * 6, 1), CFrame.new(CENTER - Vector3.zAxis * 60)
	wall.Anchored, wall.Color, wall.Material = true, Color3.fromHex("#17324F"), Enum.Material.Neon
	wall.Parent = folder
end
for index = 1, 5 do
	task.delay((index - 1) * PERIOD / 5, function()
		while _G.VfxPreview == run do
			-- From left to right it gets older or younger, depending on the moment of the picture.
			Vfx.play(NAME, CENTER + Vector3.xAxis * (3 - index) * GAP, { Scale = SCALE, Color = COLOR, Parent = folder })
			task.wait(PERIOD)
		end
	end)
end
-- The camera has to be there too, because far away effects don't play.
-- It's held every frame, because execute_luau resets the camera when it ends. Stop the playtest to get it back.
local view = CFrame.lookAt(CENTER + Vector3.new(0, GAP * 0.45, GAP * 2), CENTER + Vector3.new(0, GAP * 0.15, 0))
local RunService = game:GetService("RunService")
pcall(RunService.UnbindFromRenderStep, RunService, "VfxPreview")
RunService:BindToRenderStep("VfxPreview", 3000, function()
	workspace.CurrentCamera.CFrame = view
end)
-- Menus and their blur would be in front of it.
for _, gui in game.Players.LocalPlayer.PlayerGui:GetChildren() do
	if gui:IsA("ScreenGui") then
		gui.Enabled = false
	end
end
for _, effect in game.Lighting:GetChildren() do
	if effect:IsA("BlurEffect") then
		effect.Enabled = false
	end
end
return NAME
