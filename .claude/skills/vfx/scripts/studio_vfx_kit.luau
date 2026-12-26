-- Puts the meshes of an imported VfxKit.fbx in ReplicatedStorage.VfxMeshes, ready for src/Client/Vfx.luau.
-- Run it with execute_luau after inserting the kit in ServerStorage. It replaces meshes with the same name and keeps the others.
-- ORIGIN comes from meshes.json, which make_vfx_meshes.py writes.
local KIT = game.ServerStorage.VfxKit
local ORIGIN = {
	ColumnFoam = { 0.0082, -0.5, 0 },
	CrownFoam = { 0.0226, -0.5, -0.0051 },
	Droplet = { 0, -0.1301, 0 },
	FoamBall = { -0.006, -0.0041, -0.0299 },
	Helix = { 0, -0.4981, 0 },
	Lightning = { 0.0095, -0.4996, 0 },
	Puff = { -0.04, 0.0154, 0.0439 },
	RayFan = { 0, 0, 0 },
	RippleRing = { 0, 0, 0 },
	Shard = { 0, -0.2143, 0 },
	ShardRing = { 0.0361, -0.3955, 0.0216 },
	ShockRing = { 0, -0.5, 0 },
	SpeedLine = { 0, 0, 0 },
	SpikeBurst = { 0.0812, -0.0812, 0.0812 },
	SplashCrown = { 0.0128, -0.5, -0.0049 },
	Star = { 0, 0, 0 },
	Swoosh = { -0.0079, 0, -0.2041 },
	Vortex = { 0.0231, 0.4604, 0.0292 },
	WaterColumn = { 0, -0.5, 0 },
}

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
	copy.CollisionFidelity = Enum.CollisionFidelity.Box
	copy.Material = Enum.Material.SmoothPlastic
	copy.Color = Color3.new(1, 1, 1)
	copy.CFrame = CFrame.new()
	copy:SetAttribute("Origin", Vector3.new(origin[1], origin[2], origin[3]))
	copy.Parent = target
	count += 1
end
KIT:Destroy()
game:GetService("ChangeHistoryService"):SetWaypoint("Effect meshes")
return { count = count, problems = problems }
