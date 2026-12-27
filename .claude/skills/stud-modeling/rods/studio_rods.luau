-- Puts the imported rods in ReplicatedStorage.ToolModels.Rods, ready for src/Shared/RodModel.luau.
-- Run it with execute_luau in Edit, after AllRods.fbx, Bobbers.fbx and RodLine.fbx are imported into Workspace.
-- It replaces the rods. Without AllRods it keeps them, and only gives them the new strings and bobbers.
-- Set DATA to the text of rods.json, and ANIMATION to the ID of RodLineSway (only used with AllRods).
local DATA = [==[ ]==]
local ANIMATION = ""
local ROOT = workspace -- where the files are
local BOBBER_SCALE = 0.8 -- on the rod, next to its size in the FBX
local TURN = CFrame.Angles(0, math.rad(180), 0) -- Studio's importer turns every mesh of our FBX files half around

local data = game:GetService("HttpService"):JSONDecode(DATA)
local tools = game.ReplicatedStorage.ToolModels
local problems, count = {}, 0
local toStudio = function(p)
	return Vector3.new(p[1], p[3], -p[2]) -- Blender is Z up and faces +Y
end
local meshes, line = {}, nil
for _, part in ROOT:GetDescendants() do
	if part:IsA("MeshPart") then
		if string.match(part.Name, "^RodLine") then -- an upload may call it RodLine.001
			line = part
		else
			meshes[part.Name] = part
		end
	end
end

-- Welds part to body, so it can turn around pivot.
local function join(body, part, pivot)
	local weld = Instance.new("Weld")
	weld.Name = "Joint"
	weld.Part0, weld.Part1 = body, part
	weld.C0 = body.CFrame:Inverse() * pivot
	weld.C1 = part.CFrame:Inverse() * pivot
	weld.Parent = part
end

-- A model of all pieces in info, with its pivot at 0, 0, 0.
local function build(name, info)
	local model = Instance.new("Model")
	model.Name = name
	local pivots = {}
	for full, piece in info.parts do
		local source = meshes[full]
		if not source then
			table.insert(problems, full .. " is missing")
			continue
		end
		local size = Vector3.new(piece.size[1], piece.size[3], piece.size[2])
		if (source.Size - size).Magnitude > 0.05 then
			table.insert(problems, `{full} is {source.Size} instead of {size}`)
		end
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = string.split(full, "-")[2]
		part:SetAttribute("Kind", string.split(part.Name, "_")[1])
		part.CFrame = CFrame.new(toStudio(piece.middle)) * TURN
		part.Material = Enum.Material.SmoothPlastic
		if piece.glow then
			part.TextureID = ""
			part.Color = Color3.fromHex(piece.glow)
			part.Material = Enum.Material.Neon
		end
		part.CastShadow = false
		part.CollisionFidelity = Enum.CollisionFidelity.Box
		part.Anchored = false
		part.CanCollide, part.CanQuery, part.CanTouch, part.Massless = false, false, false, true
		part.Parent = model
		pivots[part] = CFrame.new(toStudio(piece.pivot))
		count += 1
	end
	local body = model:FindFirstChild("Body")
	if body then
		body.PivotOffset = body.CFrame:Inverse()
		model.PrimaryPart = body
		for part, pivot in pivots do
			if part ~= body then
				join(body, part, pivot)
			end
		end
	end
	return model
end

local folder = Instance.new("Folder")
folder.Name = "Rods"
for id, bobberInfo in data.bobbers do
	local model
	if meshes[id .. "-Body"] then
		model = build(id, data.rods[id])
		if ANIMATION ~= "" then
			local controller = Instance.new("AnimationController")
			Instance.new("Animator").Parent = controller
			local animation = Instance.new("Animation")
			animation.Name = "RodLineSway"
			animation.AnimationId = ANIMATION
			animation:AddTag("LoopAnimation")
			animation.Parent = controller
			controller.Parent = model
		end
	else
		model = tools.Rods[id]:Clone()
		for _, name in { "Line", "Bobber" } do
			local old = model:FindFirstChild(name)
			if old then
				old:Destroy()
			end
		end
	end
	local body = model.PrimaryPart
	model:PivotTo(CFrame.identity)

	local low, high = data.line.low, data.line.high
	local string = line:Clone()
	for _, child in string:GetChildren() do
		if not child:IsA("Bone") then
			child:Destroy() -- poses the importer leaves
		end
	end
	string.Name = "Line"
	string.CFrame = CFrame.new(toStudio({ (low[1] + high[1]) / 2, (low[2] + high[2]) / 2, (low[3] + high[3]) / 2 })) * TURN
	string.Material = Enum.Material.SmoothPlastic
	string.CastShadow = false
	string.CollisionFidelity = Enum.CollisionFidelity.Box
	string.Anchored = false
	string.Parent = model
	join(body, string, CFrame.identity)

	-- The bobber hangs from the end of the string. RodMotion keeps it there while the string sways.
	local bobber = build("Bobber", bobberInfo)
	bobber:SetAttribute("Rod", id)
	bobber:SetAttribute("Top", bobberInfo.top)
	bobber:ScaleTo(BOBBER_SCALE)
	local tie = CFrame.new(toStudio(data.line["end"])) * CFrame.Angles(math.rad(data.line.lean), 0, 0)
	bobber:PivotTo(tie * CFrame.new(0, -bobberInfo.top * BOBBER_SCALE, 0))
	bobber.Parent = model
	join(body, bobber.PrimaryPart, tie)
	model.Parent = folder
end
if #problems == 0 then
	tools.Rods:Destroy()
	folder.Parent = tools
	game:GetService("ChangeHistoryService"):SetWaypoint("Fishing rods")
end
return { meshes = count, line = line ~= nil, problems = problems }
