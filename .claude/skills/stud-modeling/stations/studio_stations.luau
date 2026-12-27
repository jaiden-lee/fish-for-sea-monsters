-- Puts the 20 anchor stations in ReplicatedStorage.AnchorStations, and makes every TrainingSpot ready for them.
-- Run it with execute_luau in Edit, after AnchorStations.fbx is imported into Workspace as AnchorStationsImport.
-- Set DATA to the text of stations.txt. Without DATA it only fits the training spots, for example after studio_connect_map.luau.
-- In the game, src/Client/TrainingAnchor.local.luau shows the station of each pond's owner and moves it.
local DATA = [==[ ]==]
local TURN = CFrame.Angles(0, math.rad(180), 0) -- Studio's importer turns every mesh of our FBX files half around

local problems, count = {}, 0
local import = workspace:FindFirstChild("AnchorStationsImport")
if import and #DATA > 5 then
	local meshes = {}
	for _, part in import:GetDescendants() do
		if part:IsA("MeshPart") then
			meshes[part.Name] = part
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = "AnchorStations"
	for line in string.gmatch(DATA, "[^\r\n]+") do
		local values = string.split(line, "|")
		local name, key = table.unpack(string.split(values[1], "-"))
		local function numbers(index)
			local list = string.split(values[index], ",")
			for i, text in list do
				list[i] = tonumber(text)
			end
			return list
		end
		local source = meshes[values[1]]
		if not source then
			table.insert(problems, values[1] .. " is missing")
			continue
		end
		local size = Vector3.new(table.unpack(numbers(3)))
		if (source.Size - size).Magnitude > 0.05 then
			table.insert(problems, `{values[1]} is {source.Size} instead of {size}`)
		end
		local model = folder:FindFirstChild(name)
		if not model then
			model = Instance.new("Model")
			model.Name = name
			model.Parent = folder
		end
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = key
		part:SetAttribute("Kind", string.split(key, "_")[1])
		part:SetAttribute("Pivot", Vector3.new(table.unpack(numbers(4))))
		part.CFrame = CFrame.new(table.unpack(numbers(2))) * TURN
		part.Material = Enum.Material.Fabric -- like the map, so nothing shines
		part.Color = Color3.new(1, 1, 1)
		if values[5] ~= "" then
			part.TextureID = ""
			part.Color = Color3.fromHex(values[5])
			part.Material = Enum.Material.Neon
		end
		if values[6] ~= "" then
			local spin = numbers(6)
			part:SetAttribute("Axis", Vector3.new(spin[1], spin[2], spin[3]))
			part:SetAttribute("Speed", spin[4]) -- degrees a second
		end
		part.CollisionFidelity = Enum.CollisionFidelity.Box
		part.Anchored, part.CastShadow = true, false
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.Parent = model
		count += 1
	end
	if #problems > 0 then
		folder:Destroy()
		return { meshes = count, problems = problems }
	end
	local old = game.ReplicatedStorage:FindFirstChild("AnchorStations")
	if old then
		old:Destroy()
	end
	folder.Parent = game.ReplicatedStorage
	import:Destroy()
end

-- The places are seen from StandSpot, like in make_stations.py.
local fitted = 0
for _, pond in workspace.Map.Ponds:GetChildren() do
	local spot = pond.TrainingSpot
	local stand = spot.StandSpot.CFrame
	for _, name in { "Frame", "Coil", "CoilTop", "Anchor", "Pulley", "StationHitbox" } do
		for _, old in spot:GetChildren() do
			if old.Name == name then
				old:Destroy()
			end
		end
	end
	local function hidden(name, at, size, collides, turn)
		local part = Instance.new("Part")
		part.Name, part.Size = name, size
		part.CFrame = stand * CFrame.new(at) * CFrame.Angles(0, turn or 0, 0)
		part.Anchored, part.Transparency, part.CastShadow = true, 1, false
		part.CanCollide, part.CanQuery, part.CanTouch = collides, false, false
		part.Parent = spot
	end
	hidden("Pulley", Vector3.new(1, 7, -9), Vector3.new(0.4, 1.56, 1.56), false) -- the rope goes over this
	hidden("Coil", Vector3.new(-5.9, 0.62, 0.4), Vector3.one, false) -- the top of the drum, where the rope ends
	hidden("AnchorTop", Vector3.new(1, 4.6, -9), Vector3.one, false) -- where the anchor hangs
	hidden("StationHitbox", Vector3.new(-6.3, -2.65, -1.4), Vector3.new(5.2, 0.7, 7.3), true)
	hidden("StationHitbox", Vector3.new(-7.2, 3.5, -3), Vector3.new(2.4, 13, 2.4), true, math.atan2(6, 8.2))
	hidden("StationHitbox", Vector3.new(-6, -0.7, 0.4), Vector3.new(3.4, 3.4, 3), true)
	fitted += 1
end
game:GetService("ChangeHistoryService"):SetWaypoint("Anchor stations")
return { meshes = count, spots = fitted, problems = problems }
