--!strict
-- Loads the meshes and textures of the fishing layers long before the first cast. Roblox only gets them once
-- the camera looks at them, which is too late for a cast that races past.
-- FishingService sends the layers this player can reach soon after they join, and each new one they unlock.

local ContentProvider = game:GetService("ContentProvider")
local Workspace = game:GetService("Workspace")

local layers = Workspace:WaitForChild("Map"):WaitForChild("FishingLayers", math.huge) :: Model

local LayerLoader = {}

local ready: { [string]: boolean } = {}

local function load(layer: Instance)
	ContentProvider:PreloadAsync({ layer })
	ready[layer.Name] = true
end

-- Waits until a layer can be shown, or until the deadline, in os.clock time. Returns if it made it.
function LayerLoader.waitFor(name: string, deadline: number): boolean
	while not ready[name] and os.clock() < deadline do
		task.wait()
	end
	return ready[name] == true
end

layers.ChildAdded:Connect(load)
for _, layer in layers:GetChildren() do
	task.spawn(load, layer)
end

return LayerLoader
