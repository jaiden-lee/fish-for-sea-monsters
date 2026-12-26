--!strict
-- Makes the sea around Beacon Falls run all the way to the horizon.
-- It's flat and never moves, so it costs almost nothing. It has two layers:
--   Studs: big parts with the same stud picture as SeaWater. The moving SeaWater lies on top of their inner edge and hides the seam.
--   Rings: plain water below the studs, which goes on to the horizon.
-- On the lowest graphics levels, Roblox doesn't draw parts that are more than about 500 studs away. That takes away many of the studs,
-- but never the rings, because they go around the island and so always count as close.
-- It's only for looks and only on this player's screen. It goes away far from Beacon Falls, so it never floods the old test map.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local config = require(Shared:WaitForChild("GameConfig")).MapMotion.FarSea
local Palette = require(Shared:WaitForChild("Palette"))

local map = Workspace:WaitForChild("Map"):WaitForChild("BeaconFalls", math.huge) :: Model
local origin = map:GetPivot() -- the middle of the hole, at the water surface
local scale = map:GetScale()
local nearColor = Palette.Map.OpenWater
local farColor = nearColor:Lerp(Palette.Map.Foam, config.FarFoam) -- what the stud picture looks like from far away

local MESH_HOLE = 97 / 320 -- how wide the opening of the SeaFloor mesh is, compared to the mesh

local function water(depth: number, color: Color3): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.Material = Enum.Material.Fabric -- the only one with no white spot from the sun
	part.Color = color
	part.Position = origin.Position - Vector3.yAxis * depth * scale
	return part
end

local function build(sheet: MeshPart, floor: MeshPart): Folder
	local folder = Instance.new("Folder")
	folder.Name = "FarSea"
	local tile, reach = config.Tile * scale, config.Reach * scale

	-- Water with the same studs as SeaWater, lined up with it.
	local function studs(x1: number, x2: number, z1: number, z2: number)
		local part = water(config.Depth, nearColor)
		part.Size = Vector3.new(x2 - x1, 0.05, z2 - z1)
		-- Turned halfway around, because that is how the stud picture lies on SeaWater.
		part.CFrame = part.CFrame * CFrame.new((x1 + x2) / 2, 0, (z1 + z2) / 2) * CFrame.Angles(0, math.pi, 0)
		local picture = Instance.new("Texture")
		picture.Face = Enum.NormalId.Top
		picture.Texture = sheet.TextureID
		picture.Transparency = config.Transparency
		picture.StudsPerTileU = tile
		picture.StudsPerTileV = tile
		picture.OffsetStudsU = x1 % tile
		picture.OffsetStudsV = z1 % tile
		picture.Parent = part
		part.Parent = folder
	end

	-- Around the island, strips make a round opening in steps. Every step stays between the two radii.
	local inner, outer = config.InnerRadius * scale, config.OuterRadius * scale
	local step = outer ^ 2 - inner ^ 2
	local z = 0
	while z < outer - 0.01 do
		local nextZ = math.min(math.sqrt(z ^ 2 + step), outer)
		local x = math.sqrt(math.max(outer ^ 2 - nextZ ^ 2, 0))
		studs(x, reach, z, nextZ)
		studs(-reach, -x, z, nextZ)
		studs(x, reach, -nextZ, -z)
		studs(-reach, -x, -nextZ, -z)
		z = nextZ
	end
	for _, side in { -1, 1 } do
		local from, to = math.min(side * outer, side * reach), math.max(side * outer, side * reach)
		studs(-reach, 0, from, to)
		studs(0, reach, from, to)
	end

	-- Every ring is the SeaFloor mesh, made wide and flat. A SpecialMesh can be bigger than a part.
	local radius = config.Rings.InnerRadius * scale
	for i = 1, config.Rings.Count do
		local ring = water(config.RingDepth + (i - 1) * config.Rings.Drop, farColor)
		ring.Size = Vector3.new(4, 0.05, 4)
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.FileMesh
		mesh.MeshId = floor.MeshId
		local width = radius * 2 / MESH_HOLE
		mesh.Scale = Vector3.new(width / floor.MeshSize.X, 0.001, width / floor.MeshSize.Z)
		mesh.Parent = ring
		ring.Parent = folder
		radius *= 3.2 -- a bit less than the mesh is wide, so the rings overlap
	end
	return folder
end

local function find(name: string): MeshPart?
	local part = map:FindFirstChild(name, true)
	return if part and part:IsA("MeshPart") then part else nil
end

local sea: Folder? = nil
while true do
	local camera = Workspace.CurrentCamera
	if camera then
		local near = (camera.CFrame.Position - origin.Position).Magnitude < config.ShowDistance
		if near and not sea then
			local sheet, floor = find("SeaWater"), find("SeaFloor") -- they can stream in late
			if sheet and floor then
				sea = build(sheet, floor)
			end
		end
		if sea then
			local parent = if near then Workspace else nil
			if sea.Parent ~= parent then
				sea.Parent = parent
			end
		end
	end
	task.wait(config.CheckTime)
end
