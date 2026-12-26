-- Run it in Edit with execute_luau after importing Ready/AllLayers.fbx, or the eight single files. finish_layers.py fills in LAYERS.
-- It puts every layer in its exact place, anchors it, and adds what an FBX can't hold: glow, tags for movement and light rays.
-- It checks the names, places and sizes of all meshes against ready.json with sums, and only removes the imported models when nothing is wrong.
local LAYERS = {} -- [layer] = { top, height, anchor = { x, y, z }, count = meshes, check = 6 sums, rays = { ... } }

local report = { meshes = 0, glow = 0, rays = 0, problems = {} }
local function problem(text: string)
	if #report.problems < 20 then table.insert(report.problems, text) end
end
local found = {} -- [layer] = { MeshPart }
local imports = {}
for _, model in workspace:GetChildren() do
	if model.Name == "AllLayers" or LAYERS[model.Name] then
		table.insert(imports, model)
		for _, part in model:GetDescendants() do
			local layer = part:IsA("MeshPart") and part.Name:match("^(%d+_%a+)%-")
			if layer then
				found[layer] = found[layer] or {}
				table.insert(found[layer], part)
			end
		end
	end
end

-- Check everything before changing anything
local shifts = {}
for name, data in LAYERS do
	local shift
	for _, part in found[name] or {} do
		if part.Name == name .. "-Scene-Still-1" then
			shift = Vector3.new(table.unpack(data.anchor)) - part.Position
		end
	end
	if not shift then problem(name .. " is missing") continue end
	local seen, count, sums = {}, 0, { 0, 0, 0, 0, 0, 0 }
	for _, part in found[name] do
		if seen[part.Name] then problem("double: " .. part.Name) continue end
		seen[part.Name] = true
		count += 1
		local weight = 0 -- 1 to 7, from the name, so swapped meshes don't cancel out
		for _, byte in { part.Name:byte(1, -1) } do weight = (weight * 31 + byte) % 1009 end
		weight = weight % 7 + 1
		local at = part.Position + shift - Vector3.new(table.unpack(data.anchor))
		for i, value in { at.X, at.Y, at.Z, part.Size.X, part.Size.Y, part.Size.Z } do sums[i] += value * weight end
		if not part.Name:match("^%d+_%a+%-([%w_]+)%-(%a+)%-([%w_]+)$") then problem("strange name: " .. part.Name) end
	end
	if count ~= data.count then problem(`{name} has {count} meshes instead of {data.count}`) end
	for i, sum in sums do
		if math.abs(sum - data.check[i]) > 3 then problem(`{name}: check {i} is {sum} instead of {data.check[i]}`) end
	end
	shifts[name] = shift
end
if #report.problems > 0 then return game:GetService("HttpService"):JSONEncode(report) end

local map = Instance.new("Model")
map.Name = "FishingLayers"
for name, data in LAYERS do
	local layer, shift = Instance.new("Model"), shifts[name]
	layer.Name, layer.Parent = name, map
	layer.ModelStreamingMode = Enum.ModelStreamingMode.Atomic -- RequestStreamAroundAsync then loads all of it
	layer:SetAttribute("Top", data.top) -- LayerMotion reads these three
	layer:SetAttribute("Height", data.height)
	layer:SetAttribute("Scale", data.scale)
	for _, part in found[name] do
		local kind, tag, count = part.Name:match("^%d+_%a+%-([%w_]+)%-(%a+)%-([%w_]+)$")
		part.CFrame += shift
		part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
		part.Material = Enum.Material.Fabric -- matte, so no light leaves a white spot
		pcall(function() part.RenderFidelity = Enum.RenderFidelity.Precise end) -- joined meshes are big, so a simpler version far away would look broken
		pcall(function() part.CollisionFidelity = Enum.CollisionFidelity.Box end)
		local glow = kind:match("^Glow_(%x+)$")
		if glow then
			-- Neon does nothing on a mesh with a texture
			part.TextureID, part.Color, part.Material = "", Color3.fromHex(glow), Enum.Material.Neon
			local hue, strong, bright = part.Color:ToHSV()
			if hue > 0.03 and hue < 0.17 and strong > 0.35 then part.Color = Color3.fromHSV(hue * 0.8, strong, bright * 0.8) end -- or gold glows plain yellow
			report.glow += 1
		end
		if tag ~= "Still" then part:AddTag(tag) end
		local with = count:match("^with(.+)$")
		if with then part:SetAttribute("Together", tonumber(with) or with) end
		part.Parent = layer
		report.meshes += 1
	end
	for _, ray in data.rays do
		local part = Instance.new("Part")
		part.Name, part.Size, part.CFrame = ray.name, Vector3.new(table.unpack(ray.size)), CFrame.new(table.unpack(ray.at))
		part.Color, part.Transparency, part.Material = Color3.fromHex(ray.color), ray.clear, Enum.Material.Neon
		part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
		if ray.tag == "LayerRay" then
			-- Three beams inside each other that fade out at both ends, so a ray has no hard edge
			part.Transparency, part.Size = 1, Vector3.one
			local ends = {}
			for i, side in { 0.5, -0.5 } do
				local attachment = Instance.new("Attachment")
				attachment.Position, attachment.Parent = Vector3.new(0, ray.size[2] * side, 0), part
				ends[i] = attachment
			end
			for _, wide in { 1.3, 0.9, 0.5 } do
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = ends[1], ends[2]
				beam.Width0, beam.Width1 = ray.size[1] * wide * 0.8, ray.size[1] * wide * 1.2
				beam.FaceCamera, beam.LightInfluence, beam.LightEmission, beam.Segments = true, 0, 0.6, 1
				beam.Color = ColorSequence.new(part.Color)
				beam.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, ray.clear), NumberSequenceKeypoint.new(1, 1),
				})
				beam.Parent = part
			end
		end
		if ray.tag then part:AddTag(ray.tag) end
		if ray.together then part:SetAttribute("Together", ray.together) end
		part.Parent = layer
		report.rays += 1
	end
	local backdrop = ({ ["7_TheVoid"] = "#1E0C2E", ["8_Unknown"] = "#052430" })[name]
	if backdrop then
		-- These two have gaps in the back wall, so this hides the sky and the outside of the other layers
		local box, size = layer:GetBoundingBox()
		local back = Instance.new("Part")
		back.Name, back.Size = "Backdrop", Vector3.new(2000, data.height, 4)
		back.Position = Vector3.new(700, data.top - data.height / 2, box.Z - size.Z / 2 - 6)
		back.Color, back.Material = Color3.fromHex(backdrop), Enum.Material.Neon -- Neon, so no light changes it
		back.Anchored, back.CanCollide, back.CanTouch, back.CanQuery, back.CastShadow = true, false, false, false, false
		back.Parent = layer
	end
end
map.Parent = workspace.Map
for _, model in imports do model:Destroy() end
game:GetService("ChangeHistoryService"):SetWaypoint("Finish fishing layers")
return game:GetService("HttpService"):JSONEncode(report)
