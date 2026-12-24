--!strict
-- What every player is carrying. Nothing is saved yet, so it's gone when they leave.
--
-- Each player has an Inventory folder with one attribute per kind of fish, set to
-- how many they carry. Only the server's changes count, clients just read it.

local Players = game:GetService("Players")

local Inventory = {}

local function folderOf(player: Player): Folder
	local existing = player:FindFirstChild("Inventory")
	if existing then
		return existing :: Folder
	end
	local folder = Instance.new("Folder")
	folder.Name = "Inventory"
	folder.Parent = player
	return folder
end

function Inventory.count(player: Player, fishId: string): number
	return (folderOf(player):GetAttribute(fishId) :: number?) or 0
end

function Inventory.add(player: Player, fishId: string)
	folderOf(player):SetAttribute(fishId, Inventory.count(player, fishId) + 1)
end

-- Returns false when the player doesn't have that fish.
function Inventory.take(player: Player, fishId: string): boolean
	local count = Inventory.count(player, fishId)
	if count < 1 then
		return false
	end
	folderOf(player):SetAttribute(fishId, if count > 1 then count - 1 else nil)
	return true
end

Players.PlayerAdded:Connect(folderOf)
for _, player in Players:GetPlayers() do
	folderOf(player)
end

return Inventory
