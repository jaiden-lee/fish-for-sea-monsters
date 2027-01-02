--!strict
-- How often something that only moves for looks has to move, so many of them stay fast. Close things move every frame,
-- far ones a bit less often, and things out of view hardly at all. The numbers are Sight in GameConfig.
--
--   Sight.look()                                  once per frame, before the others
--   local wait = Sight.every(position, radius)    seconds until it has to move again, 0 for every frame
--   if Sight.isSeen(position, radius) then

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local Power = require(script.Parent:WaitForChild("Power"))
local settings = GameConfig.Sight

local Sight = {}

local eye, ahead = Vector3.zero, -Vector3.zAxis
local cosine, sine = 0, 1 -- of the angle between the middle of the picture and its corners

function Sight.look()
	local camera = Workspace.CurrentCamera
	if camera then
		local frame, size = camera.CFrame, camera.ViewportSize
		eye, ahead = frame.Position, frame.LookVector
		local high = math.tan(math.rad(camera.FieldOfView) / 2)
		local wide = high * size.X / math.max(size.Y, 1)
		local corner = math.atan(math.sqrt(high * high + wide * wide))
		cosine, sine = math.cos(corner), math.sin(corner)
	end
end

-- Is a ball in the cone that the picture fits in? It can say yes for something just outside of the picture, but never no for something in it.
function Sight.isSeen(position: Vector3, radius: number): boolean
	local to = position - eye
	local forward = to:Dot(ahead)
	local side = math.sqrt(math.max(to:Dot(to) - forward * forward, 0))
	return side * cosine - forward * sine < radius + settings.Margin
end

function Sight.distance(position: Vector3): number
	return (position - eye).Magnitude
end

function Sight.every(position: Vector3, radius: number): number
	if not Sight.isSeen(position, radius) then
		return settings.UnseenEvery
	end
	local distance = (position - eye).Magnitude - radius
	if Power.isLight() then
		distance /= GameConfig.Power.Nearer
	end
	return if distance < settings.Near then 0 elseif distance < settings.Far then settings.MiddleEvery else settings.FarEvery
end

return Sight
