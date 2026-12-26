-- Run in Edit with execute_luau after the three files are inserted in Workspace. Set the values first.
-- Swaps every marker in the layout for its mesh, puts the map in place and checks the result.
local NAME = "BeaconFalls"
local KIT = workspace.BeaconFalls_Kit -- the inserted FBX
local LAYOUT = workspace.BeaconFalls -- the inserted RBXMX, which arrives under the name of the map
local WATER = workspace.BeaconFalls_Water -- the inserted water FBX
local MESH_TURN = 180 -- Studio's importer turns every mesh of our FBX files half around. The ray test in SKILL.md shows if this is wrong
local SHEETS = { -- from "water" in report.json: the middle of each sheet, and the size it should have. clear: 0.02 is the most solid, 1 is invisible
	{ name = "HoleFloor", size = Vector3.new(124, 14.3, 124), at = { Vector3.new(0, -9.85, 0) } },
	{ name = "SeaFloor", size = Vector3.new(640, 2.3, 640), at = { Vector3.new(0, -3.85, 0) } },
	{ name = "HoleWater", size = Vector3.new(123, 0.3, 123), clear = 0.12, at = { Vector3.zero } },
	{ name = "SeaWater", size = Vector3.new(640, 0.3, 640), clear = 0.15, at = { Vector3.zero } },
	{ name = "PenWater", size = Vector3.new(85, 0.3, 85), clear = 0.25, at = {} },
}
for i = 0, 5 do table.insert(SHEETS[5].at, Vector3.new(158 * math.cos(math.rad(60 * i)), 6.3, 158 * math.sin(math.rad(60 * i)))) end
local ANCHOR = { name = "CastDeck", at = Vector3.new(0, 3.25, 0) } -- Studio moves the layout when it inserts it. The markers with this name should have this middle, and the script moves everything back
local SCALE = 1 -- how much bigger than the file. MapMotion reads it from the model
local ORIGIN = CFrame.new(700, 25, 0) -- where 0, 0, 0 of the map goes. High enough that the floor of the hole stays above the Baseplate. No turning: the hitboxes are checked unturned
local SHRINK = { -- things that should be smaller than in the file, with their hitboxes. at: the spot on the ground they shrink towards. near: how far around it their parts are. Use {} for none
	{ name = "RodStall", at = Vector3.new(-22, 8, 99.5), near = 20, by = 0.79 },
	{ name = "BlueStall", at = Vector3.new(22, 8, 99.5), near = 20, by = 0.79 },
}

local AssetService = game:GetService("AssetService")
local turn = CFrame.Angles(0, math.rad(MESH_TURN), 0)
local layout = LAYOUT:FindFirstChild(NAME, true) or LAYOUT
local meshes, report = {}, { swapped = 0, problems = {} }
for _, m in KIT:GetDescendants() do
	if m:IsA("MeshPart") then meshes[m.Name] = m end
end

local sum, count = Vector3.zero, 0
for _, part in layout:GetDescendants() do
	if part:IsA("BasePart") and part:GetAttribute("Piece") == ANCHOR.name then
		sum, count = sum + part.Position, count + 1
	end
end
local back = CFrame.new(ANCHOR.at - sum / count)

local map = Instance.new("Model")
map.Name = NAME
map.Parent = workspace.Map
for _, group in layout:GetChildren() do
	if group:IsA("PackageLink") then continue end
	group.Parent = nil
	for n, part in group:GetDescendants() do
		if not part:IsA("BasePart") then continue end
		part.CFrame = ORIGIN * back * part.CFrame
		local piece = part:GetAttribute("Piece")
		if piece then
			local source = meshes[piece]
			if not source then table.insert(report.problems, "no mesh for " .. piece) continue end
			-- The importer may change the scale but never the proportions. Different proportions mean the mesh was turned.
			local a, b = source.MeshSize.Unit, part.Size.Unit
			if (a - b).Magnitude > 0.01 then table.insert(report.problems, piece .. " is turned or has changed shape") end
			local mesh = source:Clone()
			mesh:ClearAllChildren()
			local look = source:FindFirstChildWhichIsA("SurfaceAppearance")
			if look then look:Clone().Parent = mesh end
			mesh.Name, mesh.Size, mesh.CFrame = part.Name, part.Size, part.CFrame * turn
			mesh.Anchored, mesh.CanCollide, mesh.CanTouch, mesh.CanQuery, mesh.CastShadow = true, false, false, false, true
			mesh.Material, mesh.Color = Enum.Material.Fabric, Color3.new(1, 1, 1) -- matte, so the sun leaves no white spot
			pcall(function() mesh.CollisionFidelity = Enum.CollisionFidelity.Box end) -- the Hitboxes folder collides, not the mesh
			for _, tag in part:GetTags() do mesh:AddTag(tag) end
			for key, value in part:GetAttributes() do mesh:SetAttribute(key, value) end
			mesh:SetAttribute("MeshTurn", MESH_TURN) -- MapMotion needs it for parts it places from scratch
			mesh.Parent = part.Parent
			part:Destroy()
			report.swapped += 1
		elseif part:HasTag("MapLadder") then
			local ladder = Instance.new("TrussPart")
			ladder.Name, ladder.Anchored, ladder.Color, ladder.Material = part.Name, true, part.Color, Enum.Material.SmoothPlastic
			ladder.Size, ladder.CFrame = Vector3.new(2, math.round(part.Size.Y / 2) * 2, 2), part.CFrame
			ladder.Parent = part.Parent
			part:Destroy()
		elseif part:HasTag("MapNumber") then
			for _, face in { Enum.NormalId.Left, Enum.NormalId.Right } do
				local gui = Instance.new("SurfaceGui")
				gui.Face, gui.SizingMode, gui.PixelsPerStud = face, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40
				local text = Instance.new("TextLabel")
				text.Size, text.BackgroundTransparency, text.TextScaled = UDim2.fromScale(1, 1), 1, true
				text.Font, text.TextColor3 = Enum.Font.FredokaOne, Color3.fromHex("#14183A")
				text.Text = tostring(part:GetAttribute("Station"))
				text.Parent = gui
				gui.Parent = part
			end
		end
	end
	group.Parent = map
	task.wait()
end
-- The importer puts the bones of all sheets together in one RootPart. This gives a sheet its own bones again, read from its mesh.
-- "At" is the middle of the water a bone moves, because bones with the same name in two sheets get each other's position.
local function addBones(part: MeshPart)
	local mesh = AssetService:CreateEditableMeshAsync(part.MeshContent)
	local sum, total = {}, {}
	for _, vertex in mesh:GetVertices() do
		local weights = mesh:GetVertexBoneWeights(vertex)
		for i, bone in mesh:GetVertexBones(vertex) do
			sum[bone] = (sum[bone] or Vector3.zero) + mesh:GetPosition(vertex) * weights[i]
			total[bone] = (total[bone] or 0) + weights[i]
		end
	end
	local root = Instance.new("Bone")
	root.Name = "Root"
	for _, id in mesh:GetBones() do
		local name = mesh:GetBoneName(id)
		if name:sub(1, 4) == "Root" then root.Name = name continue end
		local bone = Instance.new("Bone")
		bone.Name, bone.CFrame = name, mesh:GetBoneCFrame(id)
		bone:SetAttribute("At", if (total[id] or 0) > 0 then sum[id] / total[id] else bone.CFrame.Position)
		bone.Parent = root
	end
	root.Parent = part
	mesh:Destroy()
end

local water = Instance.new("Model")
water.Name = "WaterSheets"
for _, sheet in SHEETS do
	local source = WATER:FindFirstChild(sheet.name, true)
	if not source then table.insert(report.problems, "no water sheet " .. sheet.name) continue end
	local real = source.Size
	if math.abs(real.X - sheet.size.X) > 0.5 or math.abs(real.Z - sheet.size.Z) > 0.5 then table.insert(report.problems, sheet.name .. " has the wrong size: " .. tostring(real)) end
	for _, at in sheet.at do
		local part = source:Clone()
		part:ClearAllChildren()
		part.CFrame = ORIGIN * CFrame.new(at) * turn
		part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
		if not sheet.clear then part.Material = Enum.Material.Fabric end -- smooth floors reflect the sky and show pale rings
		if sheet.clear then -- any number above 0 also shows the see-through spots of the picture
			part.Transparency = sheet.clear
			addBones(part)
			part:AddTag("MapWater")
		end
		part.Parent = water
	end
end
water.Parent = map
-- The game has no shadows for now. If they come back, they cost more than everything else on the map, so what's moving, tiny or a ladder has none.
for _, part in map:GetDescendants() do
	if part:IsA("BasePart") then
		local moves = part:HasTag("MapWaterRow") or part:HasTag("MapFoam") or part:HasTag("MapFloat") or part:HasTag("MapFlowers")
		local tiny = part:IsA("Part") and part.Size.X * part.Size.Y * part.Size.Z < 20
		if moves or tiny or part:IsA("TrussPart") then part.CastShadow = false end
		part.CanTouch = false
	end
end
for _, item in SHRINK do
	local at, found = ORIGIN * item.at, 0
	for _, part in map:GetDescendants() do
		if part:IsA("BasePart") and part.Name == item.name and ((part.Position - at) * Vector3.new(1, 0, 1)).Magnitude < item.near then
			part.Size *= item.by
			part.CFrame = part.CFrame.Rotation + at + (part.Position - at) * item.by
			found += 1
		end
	end
	if found == 0 then table.insert(report.problems, "nothing to shrink for " .. item.name) end
end
map.WorldPivot = ORIGIN
map:ScaleTo(SCALE)
-- Only throw the imported files away when everything went well.
if #report.problems == 0 then
	KIT:Destroy()
	LAYOUT:Destroy()
	WATER:Destroy()
end
game:GetService("ChangeHistoryService"):SetWaypoint("Assemble " .. NAME)
return report
