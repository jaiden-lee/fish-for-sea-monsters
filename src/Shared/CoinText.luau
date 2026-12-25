--!strict
-- Doubloon amounts: how they are written, and the "coin + amount" rows in GUIs.

local TextService = game:GetService("TextService")

local CoinText = {}

local SUFFIXES = { "", "K", "M", "B", "T", "Qa", "Qi" }

-- 950 -> "950", 2730000 -> "2.73M". Rounds down, so it never shows more than there is.
function CoinText.format(amount: number): string
	local index = 1
	while amount >= 1000 and index < #SUFFIXES do
		amount /= 1000
		index += 1
	end
	if index == 1 then
		return tostring(math.floor(amount))
	end
	-- Three digits at most.
	local decimals = if amount >= 100 then 0 elseif amount >= 10 then 1 else 2
	local step = 10 ^ decimals
	-- The tiny extra makes up for numbers like 1.1 being stored as 1.0999999.
	local text = string.format(`%.{decimals}f`, math.floor(amount * step + 1e-6) / step)
	if decimals > 0 then
		text = string.gsub(string.gsub(text, "0+$", ""), "%.$", "")
	end
	return text .. SUFFIXES[index]
end

-- row is a "Money" frame from the GUI templates. Makes the amount exactly as wide
-- as its text, so the coin and the text stay centered together at any size.
function CoinText.setRow(row: any, text: string)
	local size = TextService:GetTextSize(text, 100, Enum.Font.FredokaOne, Vector2.new(10000, 1000))
	row.Amount.Text = text
	row.Amount.Shape.AspectRatio = size.X / size.Y
end

return CoinText
