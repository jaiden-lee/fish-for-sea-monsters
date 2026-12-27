-- Puts the imported rods in ReplicatedStorage.ToolModels.Rods, ready for src/Shared/RodModel.luau.
-- Run it with execute_luau in Edit, after AllRods.fbx, RodLine.fbx and Bobber.fbx are imported into Workspace. It replaces rods with the same name.
-- Set DATA to the text of rods.json, and ANIMATION to the ID of RodLineSway. Rods work without the string, so LINE may be nil.
local DATA = [==[ ]==]
local ANIMATION = ""
local ROOT = workspace -- where the files are
local TURN = CFrame.Angles(0, math.rad(180), 0) -- Studio's importer turns every mesh of our FBX files half around

local data = game:GetService("HttpService"):JSONDecode(DATA)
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

local folder = Instance.new("Folder")
folder.Name = "Rods"
for id, rod in data.rods do
	local model = Instance.new("Model")
	model.Name = id
	local body
	local made = {}
	for name, info in rod.parts do
		local source = meshes[name]
		if not source then
			table.insert(problems, name .. " is missing")
			continue
		end
		local size = Vector3.new(info.size[1], info.size[3], info.size[2])
		if (source.Size - size).Magnitude > 0.05 then
			table.insert(problems, `{name} is {source.Size} instead of {size}`)
		end
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = string.split(name, "-")[2]
		part:SetAttribute("Kind", string.split(part.Name, "_")[1])
		part.CFrame = CFrame.new(toStudio(info.middle)) * TURN
		part.Material = Enum.Material.SmoothPlastic
		if info.glow then
			part.TextureID = ""
			part.Color = Color3.fromHex(info.glow)
			part.Material = Enum.Material.Neon
		end
		part.CastShadow = false
		part.CollisionFidelity = Enum.CollisionFidelity.Box
		part.Parent = model
		made[part] = CFrame.new(toStudio(info.pivot))
		if part.Name == "Body" then
			body = part
		end
		count += 1
	end
	if not body then
		continue
	end
	if line then
		local string = line:Clone()
		for _, child in string:GetChildren() do
			if not child:IsA("Bone") then
				child:Destroy() -- poses the importer leaves
			end
		end
		string.Name = "Line"
		string.Material = Enum.Material.SmoothPlastic
		string.CFrame = CFrame.new(toStudio({ (data.line.low[1] + data.line.high[1]) / 2, (data.line.low[2] + data.line.high[2]) / 2, (data.line.low[3] + data.line.high[3]) / 2 })) * TURN
		string.CastShadow = false
		string.Parent = model
		made[string] = CFrame.identity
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
	end
	body.PivotOffset = body.CFrame:Inverse()
	model.PrimaryPart = body
	for part, pivot in made do
		part.Anchored = false
		if part ~= body then
			local weld = Instance.new("Weld")
			weld.Name = "Joint"
			weld.Part0, weld.Part1 = body, part
			weld.C0 = body.CFrame:Inverse() * pivot
			weld.C1 = part.CFrame:Inverse() * pivot
			weld.Parent = part
		end
	end
	model.Parent = folder
end

-- The bobber alone, for the throw. Its pivot is the middle of its ball.
local bobber
if meshes.Bobber and meshes.BobberGlow then
	bobber = Instance.new("Model")
	bobber.Name = "Bobber"
	for source, name in { Bobber = "Body", BobberGlow = "Glow" } do
		local part = meshes[source]:Clone()
		part:ClearAllChildren()
		part.Name = name
		part.CFrame = CFrame.new(toStudio(data.bobber[source].middle)) * TURN
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
		part.CollisionFidelity = Enum.CollisionFidelity.Box
		part.Material = Enum.Material.SmoothPlastic
		if name == "Glow" then
			part.TextureID = ""
			part.Color = Color3.fromHex("#FF7466") -- Lure
			part.Material = Enum.Material.Neon
		else
			bobber.PrimaryPart = part
			part.PivotOffset = part.CFrame:Inverse()
		end
		part.Parent = bobber
	end
end

if #problems == 0 then
	local tools = game.ReplicatedStorage.ToolModels
	local old = tools:FindFirstChild("Rods")
	if old then
		old:Destroy()
	end
	folder.Parent = tools
	if bobber then
		local oldBobber = tools:FindFirstChild("Bobber")
		if oldBobber then
			oldBobber:Destroy()
		end
		bobber.Parent = tools
	end
	game:GetService("ChangeHistoryService"):SetWaypoint("Fishing rods")
end
return { meshes = count, line = line ~= nil, problems = problems }
