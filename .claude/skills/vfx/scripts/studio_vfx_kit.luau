-- Puts the meshes of an imported VfxKit.fbx in ReplicatedStorage.VfxMeshes, ready for src/Client/Vfx.luau.
-- Run it with execute_luau after inserting the kit in ServerStorage. It replaces meshes with the same name and keeps the others.
-- ORIGIN comes from meshes.json, which make_vfx_meshes.py writes.
local KIT = game.ServerStorage.VfxKit
-- Optional, the meshes with bones. Each is its own model: the bone it turns around, and the picture on it if it isn't Studs.
local RIGS = {
	Tentacle = { Model = game.ServerStorage:FindFirstChild("VfxTentacle"), First = "B1" },
	LiveCrown = { Model = game.ServerStorage:FindFirstChild("VfxLiveCrown"), First = "Root", Look = "rbxassetid://135269506681566" }, -- StudWave
	Swell = { Model = game.ServerStorage:FindFirstChild("VfxSwell"), First = "W0", Look = "rbxassetid://129480189277705" }, -- the sea of the map
}
local ORIGIN = {
	BigHook = { 0.339, 0.3817, -0 },
	ChainLink = { 0.0049, -0.005, -0.0184 },
	CloudBank = { -0.0141, -0.2183, -0.0429 },
	Cog = { 0, -0, -0 },
	Column = { 0, 0.0411, -0 },
	Cocoon = { 0.0421, -0.0268, 0.027 },
	ColumnFoam = { 0.0082, -0.5, -0 },
	Coral = { 0.0072, -0.4254, -0.0094 },
	Corona = { 0, -0, -0.0235 },
	Crack = { -0.0206, 0.0185, -0 },
	CrownFoam = { 0.0226, -0.5, -0.0051 },
	Droplet = { 0, -0.1301, -0 },
	Feather = { 0, -0, 0.0249 },
	FoamBall = { -0.006, -0.0041, -0.0299 },
	Globe = { 0, -0, -0 },
	Helix = { 0, -0.4981, -0 },
	IsleBloom = { 0.0411, -1.67, 0.0167 },
	IsleGrass = { 0.0356, 0.0188, -0.0143 },
	IsleRock = { 0.0421, 0.468, -0.0074 },
	IsleTrunk = { -0.0149, -0.6105, 0.0234 },
	LightCone = { 0, -0.5, -0 },
	Lightning = { 0.0095, -0.4996, -0 },
	LionEyes = { 0, -0.8909, 1.6182 },
	LionFace = { -0.0001, -0.0564, 1.6456 },
	LionFangs = { 0.0021, 1.192, 1.8165 },
	LionFangsLow = { 0.0026, -0.0247, 1.2207 },
	LionHead = { 0, -0.1932, 0.0846 },
	LionJaw = { 0, 0.2078, 0.3254 },
	LionMouth = { 0, 1.3333, 0.5769 },
	LionMuzzle = { 0, -0.2231, 0.4529 },
	LionTongue = { 0, 0.1946, 0.5256 },
	ManeLock = { 0.1097, -0.5, -0.2121 },
	ManeLockLeft = { -0.1097, -0.5, -0.2121 },
	Meteor = { -0.0735, 0.0375, 0.009 },
	MoonMarks = { -0.0035, -0.0014, -0.0111 },
	OrbitRing = { 0, -0, -0 },
	Pane = { -0.0357, -0.0769, -0 },
	Planet = { 0, -0, -0 },
	PlanetBig = { 0, -0, -0 },
	Puff = { -0.04, 0.0154, 0.0439 },
	RayFan = { 0, 0, -0 },
	RippleRing = { 0, -0, -0 },
	SeaArch = { 0.0024, -0.4689, -0.0004 },
	Shard = { 0, -0.2143, -0 },
	ShardRing = { 0.0361, -0.3955, 0.0216 },
	Shell = { 0, 0.3221, -0.5 },
	ShellInside = { 0, 0.9083, -0.5458 },
	ShockRing = { 0, -0.5, -0 },
	Snowflake = { 0, -0, -0 },
	SpeedLine = { 0, -0, -0 },
	SpikeBurst = { 0.0812, -0.0812, 0.0812 },
	SplashCrown = { 0.0128, -0.5, -0.0049 },
	Spout = { 0.0995, -0.5, -0.016 },
	SpoutFoam = { 0.0083, -0.5, -0 },
	SpoutLace = { 0.1545, -0.4977, -0.0011 },
	SpoutTop = { -0.0484, 0.0318, -0.0282 },
	Star = { 0, -0, -0 },
	StudBank = { -0.0141, -0.2183, -0.0429 },
	Swoosh = { -0.0079, -0, -0.2041 },
	TideCrown = { 0.0128, -0.5, -0.0049 },
	TideWave = { 0, -0.5, -0 },
	Vortex = { 0.0231, 0.4604, 0.0292 },
	WaterColumn = { 0, -0.5, -0 },
	WindCurl = { 0.342, 0.0709, -0 },
}

-- The solid ones in SHOWN of make_vfx_meshes.py. The picture is Studs of make_vfx_textures.py, and it lies over the part's own color.
-- Neon ignores it, so CatchShow takes it off the glowing copies.
local STUDS = "rbxassetid://114448604728842"
local STUDDED = {
	Shell = true, ShellInside = true, Coral = true, Tentacle = true, LionHead = true, LionMuzzle = true, LionJaw = true, ManeLock = true, ManeLockLeft = true,
	ChainLink = true, IsleRock = true, IsleGrass = true, IsleTrunk = true, IsleBloom = true, SeaArch = true,
	Planet = true, PlanetBig = true, Meteor = true, Cog = true, Feather = true, Column = true, StudBank = true,
}
-- WATER of make_vfx_meshes.py. Its picture has the studs and colors of the map's water, and white at the top.
local WAVE = "rbxassetid://135269506681566"
local WATER = {
	SplashCrown = true, TideCrown = true, CrownFoam = true, WaterColumn = true, ColumnFoam = true, RippleRing = true, ShockRing = true,
	Spout = true, SpoutLace = true, SpoutTop = true, SpoutFoam = true, TideWave = true,
}
local function addStuds(mesh: MeshPart)
	if WATER[mesh.Name] then
		local look = Instance.new("SurfaceAppearance")
		look.Name = "Water"
		look.AlphaMode = Enum.AlphaMode.Overlay
		look.ColorMap = WAVE
		look.Parent = mesh
	end
	if STUDDED[mesh.Name] then
		local look = Instance.new("SurfaceAppearance")
		look.Name = "Studs"
		look.AlphaMode = Enum.AlphaMode.Overlay
		look.ColorMap = STUDS
		look.Parent = mesh
	end
end

local target = game.ReplicatedStorage:FindFirstChild("VfxMeshes") or Instance.new("Folder")
target.Name = "VfxMeshes"
target.Parent = game.ReplicatedStorage
local count, problems = 0, {}
for _, mesh in KIT:GetDescendants() do
	if not mesh:IsA("MeshPart") then
		continue
	end
	local origin = ORIGIN[mesh.Name]
	if not origin then
		table.insert(problems, mesh.Name .. " has no ORIGIN")
		continue
	end
	local old = target:FindFirstChild(mesh.Name)
	if old then
		old:Destroy()
	end
	local copy = mesh:Clone()
	copy:ClearAllChildren()
	copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch, copy.CastShadow = true, false, false, false, false
	copy.DoubleSided = mesh.Name == "Globe" -- CatchShow also looks at it from the inside, as a sky
	copy.CollisionFidelity = Enum.CollisionFidelity.Box
	copy.RenderFidelity = Enum.RenderFidelity.Precise -- or round things get corners
	copy.Material = Enum.Material.SmoothPlastic
	copy.Color = Color3.new(1, 1, 1)
	copy.CFrame = CFrame.new()
	copy:SetAttribute("Origin", Vector3.new(origin[1], origin[2], origin[3]))
	addStuds(copy)
	copy.Parent = target
	count += 1
end
KIT:Destroy()

-- The others keep their bones.
for name, rig in RIGS do
	if not rig.Model then
		continue
	end
	local mesh = rig.Model:FindFirstChildWhichIsA("MeshPart", true)
	local first = mesh:FindFirstChild(rig.First, true)
	mesh.PivotOffset = CFrame.new(mesh.CFrame:PointToObjectSpace(first.WorldPosition))
	for _, child in mesh:GetChildren() do
		if not child:IsA("Bone") then
			child:Destroy()
		end
	end
	mesh.Name = name
	mesh.Anchored, mesh.CanCollide, mesh.CanQuery, mesh.CanTouch, mesh.CastShadow = true, false, false, false, false
	mesh.Material = Enum.Material.SmoothPlastic
	mesh.RenderFidelity = Enum.RenderFidelity.Precise
	mesh.Color = Color3.new(1, 1, 1)
	addStuds(mesh)
	if rig.Look then
		local look = Instance.new("SurfaceAppearance")
		look.Name = "Water"
		look.AlphaMode = Enum.AlphaMode.Overlay
		look.ColorMap = rig.Look
		look.Parent = mesh
	end
	local rigs = game.ReplicatedStorage:FindFirstChild("VfxRigs") or Instance.new("Folder")
	rigs.Name = "VfxRigs"
	rigs.Parent = game.ReplicatedStorage
	local old = rigs:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	mesh.Parent = rigs
	rig.Model:Destroy()
end
game:GetService("ChangeHistoryService"):SetWaypoint("Effect meshes")
return { count = count, problems = problems }
