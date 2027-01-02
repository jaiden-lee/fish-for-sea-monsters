--!strict
-- What floats around a fish with a mutation from the weather: a rain cloud, gusts, or little stars. Also the twinkle of the gems.
-- It works for every such fish in the world: in ponds, in hands and in the reveal. FishModel puts the tag on them.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FishModel = require(Shared:WaitForChild("FishModel"))
local GameConfig = require(Shared:WaitForChild("GameConfig"))
local Palette = require(Shared:WaitForChild("Palette"))
local Sight = require(script.Parent:WaitForChild("Sight"))
local Vfx = require(script.Parent:WaitForChild("Vfx"))

local settings = GameConfig.FishAuras
local meshes = ReplicatedStorage:WaitForChild("VfxMeshes")

-- Where a piece is, seen from the middle of the fish, at a time in seconds. Lengths are shares of the fish's length.
type Place = (time: number) -> CFrame
type Piece = { Part: MeshPart, Size: Vector3, Place: Place }
type Aura = {
	Model: Model,
	Body: BasePart,
	Scale: number, -- of the model when the aura was made
	Length: number, -- studs
	Top: number, -- studs from the middle to the back
	Pieces: { Piece },
	NextZap: number,
	Zaps: boolean,
	Bits: { Vfx.Lasting }, -- drops, flakes and sparkles
	BitsOn: boolean,
	Grown: number, -- how big the pieces are now
	MovedAt: number,
}
local auras: { [Model]: Aura } = {}

local function newPiece(aura: Aura, mesh: string, long: number, color: Color3, glows: boolean, place: Place): MeshPart
	local part = (meshes:WaitForChild(mesh) :: MeshPart):Clone()
	local look = part:FindFirstChildWhichIsA("SurfaceAppearance")
	if look then
		look:Destroy()
	end
	part.Name = "Aura"
	part.Color = color
	part.Material = if glows then Enum.Material.Neon else Enum.Material.SmoothPlastic
	local longest = math.max(part.Size.X, part.Size.Y, part.Size.Z)
	table.insert(aura.Pieces, { Part = part, Size = part.Size / longest * long, Place = place })
	return part
end

-- A small cloud over its back, of the same studded blocks as the clouds in the sky.
local function addCloud(aura: Aura, color: Color3): MeshPart
	local cloud = settings.Cloud
	local model = meshes:WaitForChild("StudCloud") :: Model
	local share = cloud.Long / model:GetExtentsSize().Z
	local lowest: MeshPart? = nil
	for _, block in model:GetChildren() :: { any } do
		local part = block:Clone()
		part.SurfaceAppearance.Color = color
		local offset = model:GetPivot():PointToObjectSpace(block.Position) * share
		table.insert(aura.Pieces, {
			Part = part,
			Size = block.Size * share,
			Place = function(time)
				return CFrame.new(offset + Vector3.yAxis * (aura.Top / aura.Length + cloud.Above + math.sin(time * 1.7) * 0.015))
			end,
		})
		if not lowest or block.Size.Z > (lowest :: MeshPart).Size.Z then
			lowest = part
		end
	end
	return lowest :: MeshPart
end

local BUILD: { [string]: (Aura, Color3) -> BasePart? } = {
	Rainy = function(aura)
		return addCloud(aura, Palette.Weather.Rain.Cloud)
	end,
	Snowy = function(aura)
		return addCloud(aura, Palette.Weather.Snow.Cloud)
	end,
	Lightning = function(aura)
		aura.Zaps = true
		return addCloud(aura, Palette.Weather.Thunder.Cloud)
	end,
	-- Two crescents that chase each other around it, each on its own slant.
	Windy = function(aura, color)
		for index = 0, 1 do
			local slant = math.rad(if index == 0 then 16 else -20)
			local part = newPiece(aura, "Swoosh", 1.15, color, false, function(time)
				return CFrame.Angles(slant, 0, slant / 2) * CFrame.Angles(0, time * settings.WindSpeed + math.pi * index, 0)
			end)
			part.Transparency = 0.35
		end
		return nil
	end,
	Starry = function(aura, color)
		for index = 0, 2 do
			newPiece(aura, "Star", 0.17, if index == 0 then Palette.Butter else color, true, function(time)
				local turn = time * settings.StarSpeed + index * math.pi * 2 / 3
				return CFrame.new(math.cos(turn) * 0.62, math.sin(time * 1.4 + index * 2) * 0.16, math.sin(turn) * 0.62) * CFrame.Angles(0, turn * 2, 0)
			end)
		end
		return nil
	end,
}

local function remove(model: Instance)
	local aura = auras[model :: Model]
	if aura then
		auras[model :: Model] = nil
		for _, piece in aura.Pieces do
			piece.Part:Destroy()
		end
		for _, bits in aura.Bits do
			bits.stop() -- a held fish comes back after fishing, and gets new ones
		end
	end
end

local function add(instance: Instance)
	local model = instance :: Model
	if auras[model] or not model:IsDescendantOf(Workspace) then
		return -- a picture in a menu
	end
	local body = model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart", true)
	if not body then
		return
	end
	local size = model:GetExtentsSize()
	local aura: Aura = {
		Model = model,
		Body = body,
		Scale = model:GetScale(),
		Length = math.max(size.X, size.Y, size.Z),
		Top = size.Y / 2,
		Pieces = {},
		NextZap = os.clock() + math.random() * settings.ZapEvery,
		Zaps = false,
		Bits = {},
		BitsOn = true,
		Grown = 0,
		MovedAt = 0,
	}
	auras[model] = aura

	local weather = model:GetAttribute("Weather") :: string?
	local options = { Scale = aura.Length / 10 }
	if weather and BUILD[weather] then
		local color = Palette.Mutation[weather]
		local cloud = BUILD[weather](aura, color)
		table.insert(aura.Bits, Vfx.start(`Aura{weather}`, cloud or body, { Scale = options.Scale, Color = color }))
	end
	local mutation = model:GetAttribute("Mutation") :: string
	local look = GameConfig.Mutations[mutation]
	if look and look.Twinkle then
		table.insert(aura.Bits, Vfx.start("AuraGem", body, { Scale = options.Scale, Color = Palette.Mutation[mutation], Amount = look.Twinkle }))
	end
	for _, piece in aura.Pieces do
		piece.Part.Parent = Vfx.folder()
	end
end

CollectionService:GetInstanceAddedSignal(FishModel.AURA_TAG):Connect(add)
CollectionService:GetInstanceRemovedSignal(FishModel.AURA_TAG):Connect(remove)
for _, model in CollectionService:GetTagged(FishModel.AURA_TAG) do
	task.spawn(add, model)
end

local moved: { BasePart } = {}
local frames: { CFrame } = {}
RunService.PreRender:Connect(function()
	local time = os.clock()
	Sight.look()
	table.clear(moved)
	table.clear(frames)
	for model, aura in auras do
		local at = aura.Body.Position
		local every = Sight.every(at, aura.Length)
		if time - aura.MovedAt < every then
			continue
		end
		aura.MovedAt = time
		local bitsOn = Sight.distance(at) < settings.BitsDistance + aura.Length and Sight.isSeen(at, aura.Length)
		if bitsOn ~= aura.BitsOn then
			aura.BitsOn = bitsOn
			for _, bits in aura.Bits do
				bits.set(bitsOn)
			end
		end
		if #aura.Pieces == 0 then
			continue
		end
		-- A caught fish grows during its reveal.
		local grown = model:GetScale() / aura.Scale
		local length = aura.Length * grown
		local middle = CFrame.new(at) -- pieces stay upright, whatever the fish does
		local resized = grown ~= aura.Grown
		aura.Grown = grown
		for _, piece in aura.Pieces do
			local place = piece.Place(time)
			if resized then
				piece.Part.Size = piece.Size * length
			end
			table.insert(moved, piece.Part)
			table.insert(frames, middle * (place - place.Position + place.Position * length))
		end
		if aura.Zaps and aura.BitsOn and time > aura.NextZap then
			aura.NextZap = time + settings.ZapEvery * (0.6 + math.random() * 0.8)
			Vfx.play("FishZap", aura.Body.Position + Vector3.yAxis * aura.Top * grown * 0.4, { Scale = length / 10, Color = Palette.Mutation.Lightning })
		end
	end
	if #moved > 0 then
		Workspace:BulkMoveTo(moved, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
