-- Optional. Run in Edit with execute_luau after importing Ready/AllLayers.fbx. The import is already complete and in place.
-- This adds what an FBX can't hold: glow, tags for movement and the light rays. It also anchors everything, in case that wasn't ticked,
-- and moves the stack to the right place, in case "Insert Using Scene Position" wasn't ticked. Fill in the two tables from Ready/ready.json.
local IMPORT = workspace.AllLayers -- the imported model
local ANCHOR = { name = "1_CoralReef-Scene-Still-1", at = Vector3.zero } -- the middle of this mesh, from "boxes"
local RAYS = {} -- "rays" of every layer: { layer = "1_CoralReef", name, tag, size, color, clear, neon, together, at = the 12 numbers of a CFrame }

local report = { meshes = 0, glow = 0, rays = 0, moved = 0, problems = {} }
local first = IMPORT:FindFirstChild(ANCHOR.name, true)
assert(first, "not the right model")
local shift = ANCHOR.at - first.Position
report.moved = shift.Magnitude
local map = Instance.new("Model")
map.Name = "FishingLayers"
local layers = {}
local function layerOf(name: string): Model
	local layer = layers[name]
	if not layer then
		layer = Instance.new("Model")
		layer.Name, layer.Parent, layers[name] = name, map, layer
		layer.ModelStreamingMode = Enum.ModelStreamingMode.Default
	end
	return layer
end
for _, part in IMPORT:GetDescendants() do
	if not part:IsA("MeshPart") then continue end
	local layer, kind, tag, count = part.Name:match("^(%d+_%a+)%-([%w_]+)%-(%a+)%-([%w_]+)$")
	if not layer then table.insert(report.problems, "strange name: " .. part.Name) continue end
	part.CFrame += shift
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
	part.Material = Enum.Material.Fabric -- matte, so no light leaves a white spot
	pcall(function() part.RenderFidelity = Enum.RenderFidelity.Precise end) -- joined meshes are big, so a simpler version far away would look broken
	pcall(function() part.CollisionFidelity = Enum.CollisionFidelity.Box end)
	local glow = kind:match("^Glow_(%x+)$")
	if glow then
		-- Neon does nothing on a mesh with a texture
		part.TextureID, part.Color, part.Material = "", Color3.fromHex(glow), Enum.Material.Neon
		report.glow += 1
	end
	if tag ~= "Still" then part:AddTag(tag) end
	local with = count:match("^with(.+)$")
	if with then part:SetAttribute("Together", tonumber(with) or with) end
	part.Parent = layerOf(layer)
	report.meshes += 1
end
for _, ray in RAYS do
	local part = Instance.new("Part")
	part.Name, part.Size, part.CFrame = ray.name, Vector3.new(table.unpack(ray.size)), CFrame.new(table.unpack(ray.at))
	part.Color, part.Transparency = Color3.fromHex(ray.color), ray.clear
	part.Material = if ray.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
	if ray.tag then part:AddTag(ray.tag) end
	if ray.together then part:SetAttribute("Together", ray.together) end
	part.Parent = layerOf(ray.layer)
	report.rays += 1
end
map.Parent = workspace.Map
if #report.problems == 0 then IMPORT:Destroy() end
game:GetService("ChangeHistoryService"):SetWaypoint("Finish fishing layers")
return report
