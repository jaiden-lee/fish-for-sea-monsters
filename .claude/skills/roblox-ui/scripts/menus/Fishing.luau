--!strict
-- Everything on the screen while fishing and training.

local StarterGui = game:GetService("StarterGui")

return function(Kit: any, UiStyle: any, Palette: any): { ScreenGui }
	local Ui = Palette.Ui
	local WHITE = Color3.new(1, 1, 1)

	-- Parts that cover the whole screen.
	local function layer(parent: Instance, class: string, name: string, props: { [string]: any }?): any
		local object = Kit.make(class, parent, name, 0, 0, 1280, 720, props)
		if class ~= "Frame" or not (props and props.BackgroundColor3) then
			object.BackgroundTransparency = 1
		end
		return object
	end

	-- These keep their shape on every screen.
	local function text(parent: Instance, name: string, y: number, w: number, h: number, words: string, options: any): any
		local label = Kit.text(parent, name, 640 - w / 2, y, w, h, words, options)
		label.ZIndex = 5
		return label
	end
	local function button(parent: Instance, name: string, x: number, y: number, w: number, h: number, fill: string, words: string?, options: any): any
		local made = Kit.button(parent, name, x, y, w, h, fill, words, options)
		Kit.shape(made)
		made.ZIndex = 6
		return made
	end

	-- Fishing ------------------------------------------------------------------
	local fishing = Kit.gui("FishingGui", 5, "DeviceSafeInsets")
	local minigame = layer(fishing, "Frame", "Minigame", { Visible = false })
	layer(minigame, "TextButton", "TapArea")
	local meter = Kit.box(minigame, "Meter", 905, 96, 104, 430, "Blue", { Round = 24, Outline = 6, Rim = 4, Tile = 26, StudTransparency = 0.8 })
	Kit.shape(meter)
	-- FishingController gives it the water color of the chosen region.
	Kit.pop(text(minigame, "RegionName", 36, 400, 48, "Coral Reef", { Stroke = 0.1 }))
	minigame.RegionName.Position = UDim2.fromScale(957 / 1280, 60 / 720)
	for line = 1, 5 do
		Kit.make("Frame", meter, `Line{line}`, 10, 430 * line / 6 - 2, 84, 4, { BackgroundColor3 = WHITE, BackgroundTransparency = 0.5, ZIndex = 3 })
	end
	local marker = Kit.box(meter, "Marker", -20, 418, 144, 24, "Red", { Round = 10, Outline = 4, Studs = false, Props = { ZIndex = 4 } })
	Kit.icon(marker, "Icon", -34, -20, 64, "Bobber", { Rotation = 14, ZIndex = 5 })
	Kit.text(marker, "DepthLabel", 156, -18, 190, 60, "0 m", { Align = "Left", Max = 100, Stroke = 0.1 })
	local tap = Kit.text(minigame, "TapLabel", 757, 552, 400, 56, "TAP TO THROW!", { Max = 90, Stroke = 0.1 })
	Kit.pop(tap):AddTag("UiPulse")
	button(minigame, "Leave", 545, 612, 190, 66, "Red", "LEAVE", { Pad = 10 })

	-- Which region to fish in. FishingController makes one button for each region from the template.
	local picker = Kit.box(minigame, "Regions", 40, 118, 372, 430, "Panel", {
		Round = 22, Outline = 5, Rim = 2.5, RimColor = Ui.Rim, RimTransparency = 0, Tile = 32, StudTransparency = 0.9,
		Props = { Active = true, ZIndex = 6 }, -- a tap between the buttons doesn't throw
	})
	Kit.shape(picker)
	Kit.header(picker, 58, "Blue", "Regions", false)
	local grid = Kit.group(picker, "Grid", 8, 66, 356, 356, { ZIndex = 3 })
	local cells = Instance.new("UIGridLayout")
	cells.CellSize = UDim2.fromScale(0.5, 0.25)
	cells.CellPadding = UDim2.new()
	cells.SortOrder = Enum.SortOrder.LayoutOrder
	cells.Parent = grid
	local region = Kit.button(grid, "RegionTemplate", 0, 0, 168, 79, "Gray", nil, { Pad = 5, Round = 16, Props = { Visible = false } })
	Kit.text(region.Face, "RegionName", 8, 10, 152, 34, "", { Stroke = 0.1 })
	Kit.text(region.Face, "Depth", 8, 45, 152, 23, "", { Color = Ui.TextShade, Stroke = 0.1 })

	local hud = Kit.group(fishing, "DepthHud", 320, 40, 640, 160, { Visible = false })
	Kit.text(hud, "Depth", 0, 0, 640, 100, "0 m", { Max = 100, Stroke = 0.09 })
	Kit.text(hud, "Region", 0, 102, 640, 50, "", { Color = Ui.TextShade, Stroke = 0.1 })
	-- The white flash covers everything, also next to a notch.
	local flash = Kit.gui("FlashGui", 6, "None")
	flash.ClipToDeviceSafeArea = false
	layer(flash, "Frame", "Flash", { BackgroundColor3 = Ui.Text, Visible = false })

	-- The luck dice ------------------------------------------------------------
	local luck = layer(fishing, "Frame", "LuckRoll", { Visible = false })
	layer(luck, "TextButton", "TapArea")
	local rays = Kit.make("ImageLabel", luck, "Rays", 340, -140, 600, 600, {
		BackgroundTransparency = 1, Image = UiStyle.Images.Rays, ImageColor3 = Ui.Fills.Gold.Color, ImageTransparency = 0.35, Visible = false,
	})
	Kit.shape(rays)
	local amount = text(luck, "Amount", 112, 1024, 96, "Luck x1", { Max = 100, Stroke = 0.09 })
	Kit.pop(amount)
	local rainbow = Instance.new("UIGradient")
	rainbow.Name = "Rainbow"
	rainbow.Enabled = false
	rainbow.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromHex("#FF8A8A")),
		ColorSequenceKeypoint.new(0.2, Color3.fromHex("#FFD66B")),
		ColorSequenceKeypoint.new(0.4, Color3.fromHex("#8CFF9B")),
		ColorSequenceKeypoint.new(0.6, Color3.fromHex("#7AD9FF")),
		ColorSequenceKeypoint.new(0.8, Color3.fromHex("#C79BFF")),
		ColorSequenceKeypoint.new(1, Color3.fromHex("#FF9BE8")),
	})
	rainbow.Parent = amount
	Kit.icon(amount, "CloverLeft", 100, 0, 92, "Clover", { Rotation = -12 })
	Kit.icon(amount, "CloverRight", 832, 0, 92, "Clover", { Rotation = 12 })
	text(luck, "Skip", 662, 500, 36, "CLICK TO SKIP", { Color = Ui.Text })

	local dice = Kit.group(luck, "Dice", 64, 486, 1152, 124)
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0.025, 0)
	layout.Parent = dice

	local die = Kit.group(luck, "DieTemplate", 0, 0, 124, 124, { Visible = false })
	die.Size = UDim2.fromScale(1, 1)
	Kit.shape(die)
	local ring = Kit.group(die, "Ring", 0, 0, 124, 124, { Visible = false })
	Kit.corner(ring, 30)
	Kit.border(ring, "Stroke", 7, WHITE, "Center")
	local face = Kit.icon(die, "Face", 0, 0, 124, "DieSilver")
	Kit.pop(face)
	for dot = 1, 9 do
		local column, row = (dot - 1) % 3, (dot - 1) // 3
		Kit.make("Frame", face, `Dot{dot}`, 29 + column * 25, 24 + row * 24, 16, 16, { BackgroundColor3 = Ui.Outline, ZIndex = 4 })
	end
	Kit.corner(Kit.make("Frame", face, "White", 8, 8, 108, 108, { BackgroundColor3 = WHITE, BackgroundTransparency = 1, ZIndex = 5 }), 14)
	Kit.text(die, "Multiplier", -20, -66, 164, 58, "x6", { Max = 100, Color = Ui.Fills.Gold.Color, Stroke = 0.1 })

	local spark = Kit.make("Frame", luck, "SparkTemplate", 0, 0, 16, 16, { Visible = false, ZIndex = 7 })
	Kit.shape(spark)
	Kit.border(spark, "Stroke", 3, Ui.Outline, "Outer")

	-- Only the texts of the cutscene are new. Its bars and dark edges stay the same.
	local cinema = (StarterGui :: any).CinemaGui:Clone()
	Kit.setDesign(cinema, 1280, 720)
	cinema.BiteText:Destroy()
	Kit.pop(text(cinema, "BiteText", 494, 1000, 116, "SOMETHING BIT!", { Max = 100, Color = Ui.Fills.Gold.Color, Stroke = 0.09, Props = { Visible = false } }))

	-- The catch. Its middle stays empty for the fish, and Continue is in the bottom bar.
	local old = cinema:FindFirstChild("Reveal")
	if old then
		old:Destroy()
	end
	local reveal = layer(cinema, "Frame", "Reveal", { Visible = false, ZIndex = 6 })
	layer(reveal, "TextButton", "TapArea")
	Kit.pop(text(reveal, "FishName", 96, 1100, 100, "GOLD MINNOW", { Max = 100, Stroke = 0.09 }))
	Kit.pop(text(reveal, "Rarity", 196, 600, 52, "Legendary", { Stroke = 0.1 }))
	local money = Kit.money(reveal, "Money", 390, 502, 500, 64)
	Kit.shape(money)
	Kit.pop(money)
	Kit.pop(text(reveal, "FishSize", 568, 700, 56, "HUGE (4.7)", { Stroke = 0.1 }))
	Kit.pop(text(reveal, "Continue", 660, 600, 40, "CLICK TO CONTINUE", { Color = Ui.TextShade, Stroke = 0 })):AddTag("UiPulse")

	-- Training -----------------------------------------------------------------
	local training = Kit.gui("TrainingGui", 5, "DeviceSafeInsets")
	training.Enabled = false
	text(training, "Title", 18, 700, 46, "", { Stroke = 0.1, Props = { RichText = true } })
	local bar = Kit.bar(training, "Bar", 390, 74, 500, 46, "Blue")
	Kit.shape(bar)
	Kit.icon(bar, "Icon", -38, -12, 70, "Anchor", { Rotation = -10, ZIndex = 6 })
	text(training, "BoostTime", 134, 400, 44, "", { Color = Ui.Fills.Gold.Color, Stroke = 0.1, Props = { Visible = false } })
	local gain = Kit.group(training, "GainTemplate", 350, 300, 240, 64, { Visible = false })
	Kit.shape(gain)
	Kit.icon(gain, "Icon", 0, 0, 64, "Anchor")
	Kit.text(gain, "Label", 74, 4, 166, 56, "+1", { Align = "Left", Max = 90, Stroke = 0.1 })
	button(training, "Leave", 545, 612, 190, 66, "Red", "LEAVE", { Pad = 10 })

	local boost = button(training, "Boost", 130, 270, 170, 160, "Blue", nil, { Round = 34, Outline = 5, Pulse = true, Sweep = true, Props = { Visible = false } })
	Kit.icon(boost.Face, "Hand", 32, 2, 112, "Hand", { Rotation = -8 })
	Kit.text(boost.Face, "Multiplier", 78, 88, 100, 74, "x2", { Max = 100, Stroke = 0.1, Props = { Rotation = 6, ZIndex = 5 } })
	-- Where the x2 button can show up.
	local spots = Instance.new("Folder")
	spots.Name = "BoostSpots"
	Kit.setDesign(spots, 1280, 720)
	for index, place in { { 0.17, 0.66 }, { 0.82, 0.42 }, { 0.8, 0.64 } } do
		Kit.make("Frame", spots, `Spot{index}`, 1280 * place[1], 720 * place[2], 0, 0, { Visible = false })
	end
	spots.Parent = training

	return { fishing, flash, cinema, training }
end
