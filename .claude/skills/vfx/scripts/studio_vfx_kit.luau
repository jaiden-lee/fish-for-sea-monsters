-- Puts the meshes of an imported VfxKit.fbx in ReplicatedStorage.VfxMeshes, ready for src/Client/Vfx.luau.
-- Run it with execute_luau after inserting the kit in ServerStorage. It replaces meshes with the same name and keeps the others.
-- ORIGIN comes from meshes.json, which make_vfx_meshes.py writes.
local KIT = game.ServerStorage.VfxKit
local ORIGIN = {
	ColumnFoam = { -0.0331, -0.4605, -0.011 },
	CrownFoam = { 0.0043, -0.4753, 0.0115 },
	Droplet = { 0.0, -0.1102, 0.0 },
	FoamBall = { 0.0, 0.0, 0.0 },
	Helix = { 0.0, -0.4831, 0.0 },
	Lightning = { 0.0099, -0.4769, 0.0 },
	RayFan = { 0.0, 0.0, 0.0 },
	RippleRing = { 0.0, 0.0, 0.0 },
	Shard = { 0.0, -0.2143, 0.0 },
	ShardRing = { 0.0206, -0.4112, 0.0097 },
	ShockRing = { 0.0, -0.384, 0.0 },
	SpikeBurst = { 0.0809, -0.0809, 0.0809 },
	SplashCrown = { 0.0082, -0.4701, -0.0057 },
	Swoosh = { 0.0011, 0.0, -0.1519 },
	Vortex = { 0.0347, 0.4615, 0.0 },
	WaterColumn = { 0.0052, -0.4978, -0.0186 },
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
