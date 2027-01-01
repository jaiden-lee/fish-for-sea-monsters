--!strict
-- Plays the sounds in src/Shared/Sounds.luau, on this player's own device only.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Sounds = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Sounds"))

type Sound = Sounds.Sound

local MOST_AT_ONCE = 5 -- of the same sound

local Sfx = {}

local folder = Instance.new("Folder")
folder.Name = "GameAudio"
folder.Parent = SoundService

local output = Instance.new("AudioDeviceOutput")
output.Parent = folder

local function connect(from: Instance, to: Instance)
	local wire = Instance.new("Wire")
	wire.SourceInstance = from
	wire.TargetInstance = to
	wire.Parent = from
end

local function newFader(name: string, target: Instance): AudioFader
	local fader = Instance.new("AudioFader")
	fader.Name = name
	fader.Parent = folder
	connect(fader, target)
	return fader
end

local limiter = Instance.new("AudioLimiter")
limiter.MaxLevel = Sounds.Loudest
limiter.Parent = folder
connect(limiter, output)

local effects = newFader("Effects", limiter)
local music = newFader("Music", output)
music.Volume = Sounds.Music.Volume

local function newPlayer(name: string, sound: Sound, fader: AudioFader, parent: Instance): AudioPlayer
	local player = Instance.new("AudioPlayer")
	player.Name = name
	player.Asset = `rbxassetid://{sound.Id}`
	player.Volume = sound.Volume
	player.PlaybackSpeed = sound.Speed or 1
	player.PlaybackRegion = NumberRange.new(sound.From or 0, sound.To or 600)
	if sound.Low then
		local filter = Instance.new("AudioFilter")
		filter.FilterType = Enum.AudioFilterType.Lowpass24dB
		filter.Frequency = sound.Low
		filter.Q = 0.7
		filter.Parent = player
		connect(player, filter)
		connect(filter, fader)
	else
		connect(player, fader)
	end
	player.Parent = parent
	return player
end

-- One player of every effect is ready from the start, so the first time isn't late.
local players: { [string]: { AudioPlayer } } = {}
for name, sound in Sounds.Effects do
	players[name] = { newPlayer(name, sound, effects, folder) }
end

-- Every time a player starts gets its own number, so a fade that is still waiting can't touch the next sound.
local plays: { [AudioPlayer]: number } = {}
local fades: { [AudioPlayer]: Tween } = {}

local function newPlay(player: AudioPlayer): number
	if fades[player] then
		fades[player]:Cancel()
		fades[player] = nil
	end
	plays[player] = (plays[player] or 0) + 1
	return plays[player]
end

-- Gets softer until it's silent, then stops.
local function fadeOut(player: AudioPlayer, time: number)
	local play = newPlay(player)
	local tween = TweenService:Create(player, TweenInfo.new(time, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), { Volume = 0 })
	fades[player] = tween
	tween:Play()
	task.delay(time, function()
		if plays[player] == play then
			player:Stop()
		end
	end)
end

-- Plays an effect once. volume and speed multiply the numbers in Sounds.
function Sfx.play(name: string, volume: number?, speed: number?)
	local sound = Sounds.Effects[name]
	local list = players[name]
	local player: AudioPlayer? = nil
	for _, each in list do
		if not each.IsPlaying then
			player = each
			break
		end
	end
	if not player then
		if #list < MOST_AT_ONCE then
			player = newPlayer(name, sound, effects, folder)
			table.insert(list, player :: AudioPlayer)
		else
			-- Start the oldest one again.
			player = table.remove(list, 1) :: AudioPlayer
			table.insert(list, player :: AudioPlayer)
		end
	end
	local chosen = player :: AudioPlayer
	local vary = 1 + (sound.Vary or 0) * (math.random() * 2 - 1)
	local play = newPlay(chosen)
	chosen.Volume = sound.Volume * (volume or 1)
	chosen.PlaybackSpeed = (sound.Speed or 1) * (speed or 1) * vary
	chosen.TimePosition = sound.From or 0
	chosen:Play()
	if sound.Fade and chosen.IsReady then
		local length = (math.min(sound.To or math.huge, chosen.TimeLength) - (sound.From or 0)) / chosen.PlaybackSpeed
		task.delay(math.max(length - sound.Fade, 0), function()
			if plays[chosen] == play then
				fadeOut(chosen, math.min(sound.Fade, length))
			end
		end)
	end
end

-- Plays all layers of a moment in Sounds.Moments. volume and speed count for every layer.
function Sfx.moment(name: string, volume: number?, speed: number?)
	for _, layer in Sounds.Moments[name] do
		local loud = (layer.Volume or 1) * (volume or 1)
		local fast = (layer.Speed or 1) * (speed or 1)
		if layer.Delay then
			task.delay(layer.Delay, Sfx.play, layer.Name, loud, fast)
		else
			Sfx.play(layer.Name, loud, fast)
		end
	end
end

-- Cuts an effect off, or fades it out first if there is a time.
function Sfx.stop(name: string, time: number?)
	for _, player in players[name] do
		if time and player.IsPlaying then
			fadeOut(player, time)
		else
			newPlay(player)
			player:Stop()
		end
	end
end

-- Fades out every effect that plays right now, and the loops inside of parent, which may be destroyed right after.
function Sfx.fadeAll(time: number, parent: Instance?)
	for name in players do
		for _, player in players[name] do
			if player.IsPlaying then
				fadeOut(player, time)
			end
		end
	end
	for _, loop in if parent then parent:GetDescendants() else {} do
		if loop:IsA("AudioPlayer") then
			loop.Parent = folder
			TweenService:Create(loop, TweenInfo.new(time), { Volume = 0 }):Play()
			task.delay(time, loop.Destroy, loop)
		end
	end
end

-- Repeats an effect until the returned player, or its parent, is destroyed.
function Sfx.loop(name: string, parent: Instance): AudioPlayer
	local player = newPlayer(name, Sounds.Effects[name], effects, parent)
	player.Looping = true
	player:Play()
	return player
end

-- Plays one song, and returns when it's over. Returns false if it can't load.
function Sfx.playSong(song: Sound): boolean
	local player = newPlayer("Song", song, music, folder)
	local deadline = os.clock() + 20
	while not player.IsReady and os.clock() < deadline do
		task.wait(0.2)
	end
	local canPlay = player.IsReady
	if canPlay then
		player:Play()
		player.Ended:Wait()
	end
	player:Destroy()
	return canPlay
end

-- share is a part of the normal music volume. time is in seconds.
function Sfx.fadeMusic(share: number, time: number?)
	TweenService:Create(music, TweenInfo.new(time or Sounds.Music.FadeTime), { Volume = Sounds.Music.Volume * share }):Play()
end

return Sfx
