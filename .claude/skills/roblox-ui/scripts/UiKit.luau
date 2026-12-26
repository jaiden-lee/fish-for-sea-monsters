--!strict
-- Draws menus in Studio's Edit mode. It's only for building, and never part of the game.
--
-- You give every place and size in design pixels of the parent, and the kit writes them as Scale,
-- so menus grow and shrink with the screen. x and y are the top left corner.
-- Examples: the files in menus.

export type Fill = { Top: Color3, Bottom: Color3, Shadow: Color3, IsLight: boolean? }
type Props = { [string]: any }

return function(Palette: any, UiStyle: any)
	local Ui = Palette.Ui
	local WHITE = Color3.new(1, 1, 1)
	local Kit = {}

	local design: { [Instance]: Vector2 } = setmetatable({}, { __mode = "k" }) :: any

	local function apply(object: any, props: Props?)
		for key, value in props or {} do
			object[key] = value
		end
	end

	local function shortSide(object: Instance): number
		local size = design[object]
		return math.min(size.X, size.Y)
	end

	function Kit.fillOf(fill: string | Fill): Fill
		return if type(fill) == "string" then Ui.Fills[fill] else fill
	end

	-- For objects that didn't come from the kit, such as a ScreenGui.
	function Kit.setDesign(object: Instance, w: number, h: number)
		design[object] = Vector2.new(w, h)
	end

	function Kit.make(class: string, parent: Instance, name: string, x: number, y: number, w: number, h: number, props: Props?): any
		local object = Instance.new(class) :: any
		local size = design[parent]
		assert(size, `{parent:GetFullName()} has no design size`)
		object.Name = name
		object.AnchorPoint = Vector2.new(0.5, 0.5)
		object.Position = UDim2.fromScale((x + w / 2) / size.X, (y + h / 2) / size.Y)
		object.Size = UDim2.fromScale(w / size.X, h / size.Y)
		object.BorderSizePixel = 0
		design[object] = Vector2.new(w, h)
		if object:IsA("GuiButton") then
			object.AutoButtonColor = false
		end
		if object:IsA("TextButton") then
			object.Text = ""
		end
		apply(object, props)
		object.Parent = parent
		return object
	end

	-- A frame that only holds other things.
	function Kit.group(parent: Instance, name: string, x: number, y: number, w: number, h: number, props: Props?): any
		local group = Kit.make("Frame", parent, name, x, y, w, h, props)
		group.BackgroundTransparency = 1
		return group
	end

	function Kit.shape(object: Instance, dominant: Enum.DominantAxis?): UIAspectRatioConstraint
		local shape = Instance.new("UIAspectRatioConstraint")
		shape.Name = "Shape"
		shape.AspectRatio = design[object].X / design[object].Y
		if dominant then
			shape.AspectType = Enum.AspectType.ScaleWithParentSize
			shape.DominantAxis = dominant
		end
		shape.Parent = object
		return shape
	end

	function Kit.pop(object: Instance): UIScale
		local pop = Instance.new("UIScale")
		pop.Name = "Pop"
		pop.Parent = object
		return pop
	end

	-- round is in design pixels.
	function Kit.corner(object: Instance, round: number): UICorner
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(math.min(round / shortSide(object), 0.5), 0)
		corner.Parent = object
		return corner
	end

	function Kit.border(object: Instance, name: string, pixels: number, color: Color3, side: string, props: Props?): UIStroke
		local stroke = Instance.new("UIStroke") :: any
		stroke.Name = name
		stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		stroke.LineJoinMode = Enum.LineJoinMode.Round
		stroke.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
		stroke.BorderStrokePosition = (Enum.BorderStrokePosition :: any)[side]
		stroke.Thickness = pixels / shortSide(object)
		stroke.Color = color
		apply(stroke, props)
		stroke.Parent = object
		return stroke
	end

	function Kit.gradient(object: Instance, top: Color3, bottom: Color3): UIGradient
		local gradient = Instance.new("UIGradient")
		gradient.Name = "Fill"
		gradient.Rotation = 90
		gradient.Color = ColorSequence.new(top, bottom)
		gradient.Parent = object
		return gradient
	end

	local function overlay(object: any, class: string, name: string, round: number, props: Props): any
		local size = design[object]
		local layer = Kit.make(class, object, name, 0, 0, size.X, size.Y, { BackgroundTransparency = 1 })
		apply(layer, props)
		Kit.corner(layer, round)
		return layer
	end

	-- The square studs. The tile is the only size in pixels, so studs look the same everywhere.
	function Kit.studs(object: any, round: number, tile: number?, transparency: number?)
		overlay(object, "ImageLabel", "StudOverlay", round, {
			Image = UiStyle.Images.Stud,
			ScaleType = Enum.ScaleType.Tile,
			TileSize = UDim2.fromOffset(tile or 28, tile or 28),
			ImageTransparency = transparency or 0.82,
			ZIndex = 2,
		})
	end

	-- Diagonal bands of light. They stay still.
	function Kit.shine(object: any, round: number, transparency: number?)
		overlay(object, "ImageLabel", "Shine", round, {
			Image = UiStyle.Images.Shine,
			ScaleType = Enum.ScaleType.Crop,
			ImageTransparency = transparency or 0.86,
			ZIndex = 2,
		})
	end

	-- A band of light that slides over now and then. UiEffects moves it.
	function Kit.sweep(object: any, round: number)
		local sweep = overlay(object, "Frame", "Sweep", round, {
			BackgroundTransparency = 0,
			BackgroundColor3 = WHITE,
			ZIndex = 2,
		})
		local light = Instance.new("UIGradient")
		light.Name = "Light"
		light.Rotation = 20
		light.Offset = Vector2.new(1.5, 0)
		light.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.4, 1),
			NumberSequenceKeypoint.new(0.5, 0.55),
			NumberSequenceKeypoint.new(0.6, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
		light:AddTag("UiSweep")
		light.Parent = sweep
	end

	type BoxOptions = {
		Round: number?,
		Outline: number?, -- thickness, 0 for none
		Rim: number?, -- the light line inside the outline
		RimColor: Color3?,
		RimTransparency: number?,
		Studs: boolean?,
		Tile: number?,
		StudTransparency: number?,
		Shine: boolean?,
		Props: Props?,
	}

	-- A filled, outlined, studded box: the base of panels, cards, buttons and bars.
	function Kit.box(parent: Instance, name: string, x: number, y: number, w: number, h: number, fill: string | Fill, options: BoxOptions?): any
		local o: BoxOptions = options or {}
		local colors = Kit.fillOf(fill)
		local round = o.Round or 12
		local box = Kit.make("Frame", parent, name, x, y, w, h, { BackgroundColor3 = WHITE })
		Kit.gradient(box, colors.Top, colors.Bottom)
		Kit.corner(box, round)
		local outline = o.Outline or 4
		if outline > 0 then
			Kit.border(box, "Outline", outline, Ui.Outline, "Outer")
		end
		if (o.Rim or 2) > 0 then
			Kit.border(box, "Rim", o.Rim or 2, o.RimColor or Palette.Pearl, "Inner", {
				Transparency = o.RimTransparency or 0.55,
				ZIndex = 2,
			})
		end
		if o.Studs ~= false then
			Kit.studs(box, round, o.Tile, o.StudTransparency)
		end
		if o.Shine then
			Kit.shine(box, round)
		end
		apply(box, o.Props)
		return box
	end

	type TextOptions = {
		Align: string?, -- "Left", "Center" or "Right"
		Color: Color3?,
		Fill: Fill?, -- a gradient over the text
		Max: number?, -- the biggest text size
		Stroke: number?, -- a share of the text size, 0 for none
		Props: Props?,
	}

	function Kit.text(parent: Instance, name: string, x: number, y: number, w: number, h: number, text: string, options: TextOptions?): any
		local o: TextOptions = options or {}
		local label = Kit.make("TextLabel", parent, name, x, y, w, h, {
			BackgroundTransparency = 1,
			Font = Enum.Font.FredokaOne,
			Text = text,
			TextScaled = true,
			TextColor3 = o.Color or Ui.Text,
			TextXAlignment = (Enum.TextXAlignment :: any)[o.Align or "Center"],
			ZIndex = 3,
		})
		if o.Fill then
			Kit.gradient(label, o.Fill.Top, o.Fill.Bottom)
		end
		local limit = Instance.new("UITextSizeConstraint")
		limit.MaxTextSize = o.Max or 48
		limit.Parent = label
		local thickness = o.Stroke or 0.08
		if thickness > 0 then
			local stroke = Instance.new("UIStroke")
			stroke.Name = "Stroke"
			stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
			stroke.LineJoinMode = Enum.LineJoinMode.Round
			stroke.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
			stroke.Color = Ui.TextOutline
			stroke.Thickness = thickness
			stroke.Parent = label
		end
		apply(label, o.Props)
		return label
	end

	Kit.TITLE = { Top = Ui.Text, Bottom = Ui.TextShade, Shadow = Ui.Outline } :: Fill

	function Kit.icon(parent: Instance, name: string, x: number, y: number, size: number, icon: string, props: Props?): any
		local image = Kit.make("ImageLabel", parent, name, x, y, size, size, { BackgroundTransparency = 1, ZIndex = 3 })
		UiStyle.setIcon(image, icon)
		Kit.shape(image)
		apply(image, props)
		return image
	end

	type ButtonOptions = {
		Pad: number?, -- how much bigger than the face the part to tap is, on each side
		Round: number?,
		Max: number?,
		TextHeight: number?, -- a share of the height
		Sweep: boolean?,
		Pulse: boolean?,
		Outline: number?,
		Props: Props?,
	}

	-- The button itself is only the place to tap. Its Face moves, and its Shadow stays behind.
	function Kit.button(parent: Instance, name: string, x: number, y: number, w: number, h: number, fill: string, text: string?, options: ButtonOptions?): any
		local o: ButtonOptions = options or {}
		local pad = o.Pad or 0
		local round = o.Round or math.min(w, h) * 0.24
		local outline = o.Outline or 3.5
		local colors = Kit.fillOf(fill)
		local button = Kit.make("TextButton", parent, name, x - pad, y - pad, w + pad * 2, h + pad * 2, { BackgroundTransparency = 1 })
		button:AddTag("UiButton")

		local shadow = Kit.make("Frame", button, "Shadow", pad, pad, w, h, { BackgroundColor3 = colors.Shadow, ZIndex = 0 })
		shadow.Position += UDim2.fromScale(0, 0.06 * h / (h + pad * 2) + 0.02)
		Kit.corner(shadow, round)
		Kit.border(shadow, "Outline", outline, Ui.Outline, "Outer")

		local face = Kit.box(button, "Face", pad, pad, w, h, fill, {
			Round = round,
			Outline = outline,
			Rim = 2.5,
			RimTransparency = 0.35,
			Tile = 22,
			StudTransparency = 0.85,
		})
		Kit.pop(face)
		if o.Sweep then
			Kit.sweep(face, round)
		end
		if text then
			local share = o.TextHeight or 0.6
			Kit.text(face, "Label", w * 0.06, h * (0.5 - share / 2), w * 0.88, h * share, text, { Max = o.Max, Stroke = 0.09 })
		end
		UiStyle.paint(button, colors)
		if o.Pulse then
			local pulse = Kit.pop(button)
			pulse.Name = "Pulse"
			pulse:AddTag("UiPulse")
		end
		apply(button, o.Props)
		return button
	end

	-- A coin and an amount, for CoinText.setRow. align is "Left", "Center" or "Right".
	-- onButton is for Gold buttons, where the text is Ink.
	function Kit.money(parent: Instance, name: string, x: number, y: number, w: number, h: number, align: string?, onButton: boolean?): any
		local row = Kit.group(parent, name, x, y, w, h, { ZIndex = 3 })
		local layout = Instance.new("UIListLayout")
		layout.FillDirection = Enum.FillDirection.Horizontal
		layout.HorizontalAlignment = (Enum.HorizontalAlignment :: any)[align or "Center"]
		layout.VerticalAlignment = Enum.VerticalAlignment.Center
		layout.SortOrder = Enum.SortOrder.LayoutOrder
		layout.Padding = UDim.new(0.02, 0)
		layout.Parent = row
		Kit.icon(row, "Coin", 0, 0, h, "Coin", { LayoutOrder = 1 })
		local gold = Ui.Fills.Gold
		local amount = Kit.text(row, "Amount", 0, 0, w, h * 0.96, "0", {
			Color = if onButton then Palette.Ink else nil,
			Fill = if onButton then nil else gold,
			Stroke = 0.1,
			Props = { LayoutOrder = 2 },
		})
		amount.Stroke.Enabled = not onButton
		Kit.shape(amount)
		return row
	end

	-- A sunk-in bar. Its Level grows, and Amount is the text on it.
	function Kit.bar(parent: Instance, name: string, x: number, y: number, w: number, h: number, fill: string | Fill): any
		local bar = Kit.box(parent, name, x, y, w, h, "Well", { Round = h * 0.4, Outline = 3, RimTransparency = 0.8, Studs = false })
		local inside = Kit.box(bar, "Level", 0, 0, w, h, fill, { Round = h * 0.4, Outline = 0, Rim = 2, RimTransparency = 0.4, Tile = 18 })
		inside.AnchorPoint = Vector2.new(0, 0.5)
		inside.Position = UDim2.fromScale(0, 0.5)
		Kit.text(bar, "Amount", w * 0.05, h * 0.1, w * 0.9, h * 0.8, "", { Stroke = 0.1, Props = { ZIndex = 4 } })
		return bar
	end

	-- A list that scrolls. Pictures and strokes near its edge need inset, or they are cut off.
	function Kit.list(parent: Instance, name: string, x: number, y: number, w: number, h: number, gap: number, direction: string?): any
		local isAcross = direction == "X"
		local list = Kit.make("ScrollingFrame", parent, name, x, y, w, h, {
			BackgroundTransparency = 1,
			CanvasSize = UDim2.new(),
			AutomaticCanvasSize = if isAcross then Enum.AutomaticSize.X else Enum.AutomaticSize.Y,
			ScrollingDirection = if isAcross then Enum.ScrollingDirection.X else Enum.ScrollingDirection.Y,
			ScrollBarThickness = 8,
			ScrollBarImageColor3 = Ui.Fills.Blue.Top,
			ElasticBehavior = Enum.ElasticBehavior.WhenScrollable,
			ZIndex = 3,
		})
		local layout = Instance.new("UIListLayout")
		layout.Name = "Layout"
		layout.SortOrder = Enum.SortOrder.LayoutOrder
		layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
		layout.Padding = UDim.new(gap / (if isAcross then w else h), 0)
		if isAcross then
			layout.FillDirection = Enum.FillDirection.Horizontal
			layout.VerticalAlignment = Enum.VerticalAlignment.Center
			layout.HorizontalAlignment = Enum.HorizontalAlignment.Left
		end
		layout.Parent = list
		local padding = Instance.new("UIPadding")
		local across, down = UDim.new(5 / w, 0), UDim.new(6 / h, 0)
		padding.PaddingLeft = across
		padding.PaddingRight = if isAcross then across else UDim.new(14 / w, 0) -- next to the scroll bar
		padding.PaddingTop, padding.PaddingBottom = down, down
		padding.Parent = list
		return list
	end

	function Kit.picture(parent: Instance, x: number, y: number, size: number): any
		return Kit.make("ViewportFrame", parent, "Picture", x, y, size, size, {
			BackgroundTransparency = 1,
			Ambient = Color3.fromRGB(190, 190, 200),
			LightColor = Color3.fromRGB(255, 250, 240),
			LightDirection = Vector3.new(1, -1.2, 0.6),
			ZIndex = 3,
		})
	end

	-- The card of a fish the player owns: its picture, name, details and income. FishCard fills it in.
	-- parent is the ScreenGui, and w is how wide the list it goes into is.
	function Kit.fishCard(parent: Instance, w: number, h: number, infoWidth: number): any
		local card = Kit.box(parent, "CardTemplate", 0, 0, w, h, "Card", { Round = 16, Outline = 3, Rim = 2, RimTransparency = 0.45, StudTransparency = 0.88 })
		card.Size = UDim2.fromScale(0.985, 1)
		card.Visible = false
		Kit.shape(card, Enum.DominantAxis.Width)
		local side = h - 22
		local square = Kit.box(card, "Square", 11, 11, side, side, Ui.Rarity.Common, { Round = 12, Outline = 3, Rim = 2, Tile = 20, Shine = true, Props = { ZIndex = 3 } })
		Kit.picture(square, 3, 3, side - 6)
		local info = Kit.group(card, "Info", h + 2, 8, infoWidth, h - 16, { ZIndex = 3 })
		local layout = Instance.new("UIListLayout")
		layout.SortOrder = Enum.SortOrder.LayoutOrder
		layout.VerticalAlignment = Enum.VerticalAlignment.Center
		layout.Padding = UDim.new(0.02, 0)
		layout.Parent = info
		Kit.text(info, "Mutation", 0, 0, infoWidth, 19, "", { Align = "Left", Props = { LayoutOrder = 1 } })
		Kit.text(info, "CreatureName", 0, 0, infoWidth, 29, "", { Align = "Left", Stroke = 0.1, Props = { LayoutOrder = 2 } })
		Kit.text(info, "Details", 0, 0, infoWidth, 18, "", { Align = "Left", Color = Ui.TextShade, Props = { LayoutOrder = 3 } })
		Kit.money(info, "Money", 0, 0, infoWidth, 25, "Left").LayoutOrder = 4
		return card
	end

	function Kit.gui(name: string, order: number, insets: string?): ScreenGui
		local gui = Instance.new("ScreenGui")
		gui.Name = name
		gui.DisplayOrder = order
		gui.ResetOnSpawn = false
		gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
		gui.ScreenInsets = (Enum.ScreenInsets :: any)[insets or "CoreUISafeInsets"]
		design[gui] = Vector2.new(1280, 720)
		return gui
	end

	-- A group that a script sizes to the screen with UiStyle.size. anchor is the point that stays at x and y,
	-- which are shares of the screen.
	function Kit.root(gui: ScreenGui, name: string, w: number, h: number, x: number, y: number, anchor: Vector2): any
		local root = Kit.group(gui, name, 0, 0, w, h)
		root.AnchorPoint = anchor
		root.Position = UDim2.fromScale(x, y)
		root:SetAttribute("Design", Vector2.new(w, h))
		Kit.shape(root)
		return root
	end

	-- A window in the middle of the screen, for UiStyle.fit and UiStyle.setOpen.
	function Kit.panel(gui: ScreenGui, w: number, h: number): any
		local size = design[gui]
		local panel = Kit.box(gui, "Panel", (size.X - w) / 2, (size.Y - h) / 2, w, h, "Panel", {
			Round = 22, Outline = 5, Rim = 2.5, RimColor = Palette.Muted, RimTransparency = 0, Tile = 32, StudTransparency = 0.9,
		})
		panel.BackgroundTransparency = 0.15
		panel.Active = true -- clicks don't go through to the world
		panel:SetAttribute("Design", Vector2.new(w, h))
		Kit.shape(panel)
		Kit.pop(panel)
		return panel
	end

	-- The colored strip at the top, with a title and maybe a red X.
	function Kit.header(panel: Instance, h: number, fill: string, title: string, hasClose: boolean): any
		local w = design[panel].X
		local header = Kit.box(panel, "Header", 0, 0, w, h, fill, {
			Round = 0, Outline = 0, Rim = 0, Tile = 28, StudTransparency = 0.84, Shine = true, Props = { ZIndex = 4 },
		})
		local round = UDim.new(math.min(20 / h, 0.5), 0)
		for _, object in header:GetDescendants() do
			if object:IsA("UICorner") then
				local corner = object :: any
				corner.TopLeftRadius, corner.TopRightRadius = round, round
				corner.BottomLeftRadius, corner.BottomRightRadius = UDim.new(), UDim.new()
			end
		end
		Kit.make("Frame", header, "Line", 0, h - 4, w, 4, { BackgroundColor3 = Ui.Outline, ZIndex = 3 })
		Kit.make("Frame", header, "Light", 8, 4, w - 16, 3, { BackgroundColor3 = Palette.Pearl, BackgroundTransparency = 0.5, ZIndex = 3 })
		Kit.text(header, "Title", 22, h * 0.13, w - 110, h * 0.72, title, { Align = "Left", Fill = Kit.TITLE, Stroke = 0.1 })
		if hasClose then
			local close = Kit.button(header, "Close", w - 58, (h - 48) / 2 - 2, 46, 44, "Red", nil, { Pad = 14, Round = 11, Props = { ZIndex = 5 } })
			Kit.icon(close.Face, "Icon", 10, 9, 26, "Close")
		end
		return header
	end

	return Kit
end
