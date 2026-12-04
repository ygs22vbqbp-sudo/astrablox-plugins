--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Shop (LocalScript, StarterPlayer.StarterPlayerScripts.AstraUI.Shop)

	Category tabs, search, sort, a responsive grid of item cards (icon, name, rarity, price, Buy / Owned), a confirm
	dialog, and a server purchase with a toast for the result. Opens from the HUD's Shop button, B, or ButtonY.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local AstraUI = ReplicatedStorage:WaitForChild("AstraUI")
local UIKit = require(AstraUI:WaitForChild("UIKit"))
local Net = require(AstraUI:WaitForChild("Net"))
local Catalog = require(AstraUI:WaitForChild("Catalog"))
local T = UIKit.Theme

local purchase = Net.func("AstraUI_Purchase")
local dataChanged = Net.event("AstraUI_DataChanged")
local getData = Net.func("AstraUI_GetData")

local screen = UIKit.screen("ShopGui", 20)
local win = UIKit.window(screen, { name = "Shop", title = "Shop", size = Vector2.new(780, 520) })

local data = { Coins = 0, Owned = {}, Counts = {} }
local category, query, sortIndex = "Featured", "", 1
local SORTS = { "Featured", "Price: low to high", "Price: high to low", "Rarity", "Name" }

-- header coins
local coinHolder = UIKit.new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -44, 0.5, 0), Size = UDim2.fromOffset(140, 24), ZIndex = 23, Parent = win.Header }, {
	UIKit.list(Enum.FillDirection.Horizontal, 0, Enum.HorizontalAlignment.Right, Enum.VerticalAlignment.Center),
})
local coinLabel = UIKit.coins(coinHolder, 0, 22)
coinLabel.ZIndex = 23

-- toolbar: tabs on the left, search and sort on the right
local toolbar = UIKit.new("Frame", { Name = "Toolbar", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 40), Parent = win.Body })
local tabsHost = UIKit.new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(1, -320, 1, 0), Parent = toolbar })
local right = UIKit.new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 310, 1, 0), Parent = toolbar }, {
	UIKit.list(Enum.FillDirection.Horizontal, T.Space.S, Enum.HorizontalAlignment.Right),
})

local grid = UIKit.new("ScrollingFrame", {
	Name = "Grid",
	BackgroundTransparency = 1,
	Position = UDim2.fromOffset(0, 52),
	Size = UDim2.new(1, 0, 1, -52),
	CanvasSize = UDim2.new(),
	AutomaticCanvasSize = Enum.AutomaticSize.Y,
	ScrollBarThickness = 4,
	ScrollBarImageColor3 = T.Line,
	ScrollingDirection = Enum.ScrollingDirection.Y,
	Parent = win.Body,
}, { UIKit.padding(2, 2) }) :: ScrollingFrame
local layout = UIKit.new("UIGridLayout", { CellPadding = UDim2.fromOffset(12, 12), CellSize = UDim2.fromOffset(170, 220), SortOrder = Enum.SortOrder.LayoutOrder, Parent = grid }) :: UIGridLayout
local empty = UIKit.text({ Text = "Nothing matches that search.", TextColor3 = T.Dim, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.fromOffset(0, 120), Size = UDim2.new(1, 0, 0, 24), Visible = false, Parent = win.Body })

-- 2 to 5 columns, whatever fits
local function fitColumns()
	local w = grid.AbsoluteSize.X / ((screen:FindFirstChild("Scale") :: UIScale).Scale)
	local cols = math.clamp(math.floor((w + 12) / (150 + 12)), 2, 5)
	local cell = math.floor((w - 12 * (cols - 1) - 6) / cols)
	layout.CellSize = UDim2.fromOffset(cell, math.floor(cell * 1.3))
end
grid:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitColumns)

local function iconFor(parent: Instance, item)
	local color = T.Rarity[item.rarity] or T.Dim
	local box = UIKit.new("Frame", { Name = "Art", BackgroundColor3 = T.Panel, Size = UDim2.new(1, 0, 0.5, 0), Parent = parent }, {
		UIKit.corner(T.Radius.L),
		UIKit.gradient(color:Lerp(T.Panel, 0.55), T.Panel, 90),
	})
	if item.icon and item.icon ~= "rbxassetid://0" then
		UIKit.new("ImageLabel", { BackgroundTransparency = 1, Image = item.icon, ScaleType = Enum.ScaleType.Fit, Size = UDim2.fromScale(0.8, 0.8), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Parent = box })
	else
		UIKit.text({ Text = item.name:sub(1, 1), TextSize = 40, Weight = Enum.FontWeight.Heavy, TextColor3 = color, TextXAlignment = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1), Parent = box })
	end
end

local function buy(item)
	local ok = UIKit.confirm(screen, {
		title = "Buy " .. item.name .. "?",
		text = item.price == 0 and "It's free." or ("It costs " .. UIKit.formatNumber(item.price) .. " coins. You have " .. UIKit.formatNumber(data.Coins) .. "."),
		confirmText = "Buy",
	})
	if not ok then
		return
	end
	local res = purchase:InvokeServer(item.id)
	if type(res) ~= "table" then
		UIKit.toast(screen, "The shop didn't answer. Try again.", "bad")
	elseif not res.ok then
		UIKit.toast(screen, res.message or "That didn't work.", "bad")
	end
end

local function render()
	for _, c in ipairs(grid:GetChildren()) do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	local list = {}
	local q = query:lower()
	for _, item in ipairs(Catalog.Items) do
		local inCat = category == "Featured" and item.featured or item.category == category
		if inCat and (q == "" or item.name:lower():find(q, 1, true)) then
			table.insert(list, item)
		end
	end
	local sortBy = SORTS[sortIndex]
	table.sort(list, function(a, b)
		if sortBy == "Price: low to high" then
			return a.price < b.price
		elseif sortBy == "Price: high to low" then
			return a.price > b.price
		elseif sortBy == "Rarity" then
			return (T.RarityOrder[a.rarity] or 0) > (T.RarityOrder[b.rarity] or 0)
		elseif sortBy == "Name" then
			return a.name < b.name
		end
		return a.order < b.order
	end)
	empty.Visible = #list == 0
	for i, item in ipairs(list) do
		local owned = item.kind == "permanent" and data.Owned[item.id]
		local color = T.Rarity[item.rarity] or T.Dim
		local card = UIKit.new("Frame", { Name = item.id, BackgroundColor3 = T.Bg, LayoutOrder = i, Parent = grid }, {
			UIKit.corner(T.Radius.L),
			UIKit.stroke(owned and T.Good or T.Line, 1, owned and 0.3 or 0),
			UIKit.padding(T.Space.S),
			UIKit.list(Enum.FillDirection.Vertical, 6),
		})
		iconFor(card, item)
		UIKit.text({ Text = item.name, Weight = Enum.FontWeight.Bold, TextSize = 15, TextTruncate = Enum.TextTruncate.AtEnd, TextWrapped = false, Size = UDim2.new(1, 0, 0, 18), LayoutOrder = 2, Parent = card })
		UIKit.text({ Text = item.rarity .. (item.kind == "consumable" and ("  ·  x" .. (data.Counts[item.id] or 0)) or ""), TextColor3 = color, TextSize = 12, Weight = Enum.FontWeight.SemiBold, Size = UDim2.new(1, 0, 0, 14), LayoutOrder = 3, Parent = card })
		local foot = UIKit.new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 36), LayoutOrder = 4, Parent = card })
		if owned then
			UIKit.text({ Text = "Owned", TextColor3 = T.Good, Weight = Enum.FontWeight.Bold, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1), Parent = foot })
		else
			local priceRow = UIKit.new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(0.5, 0, 1, 0), Parent = foot }, { UIKit.list(Enum.FillDirection.Horizontal, 0, Enum.HorizontalAlignment.Left, Enum.VerticalAlignment.Center) })
			if item.price == 0 then
				UIKit.text({ Text = "Free", Weight = Enum.FontWeight.Bold, TextColor3 = T.Good, Size = UDim2.fromScale(1, 1), Parent = priceRow })
			else
				UIKit.coins(priceRow, item.price, 18)
			end
			local b = UIKit.button({ text = "Buy", style = data.Coins >= item.price and "primary" or "secondary", size = UDim2.new(0.5, -4, 1, 0), position = UDim2.fromScale(1, 0), anchor = Vector2.new(1, 0), parent = foot, textSize = 14, onClick = function()
				buy(item)
			end })
			b.Name = "Buy"
		end
		UIKit.tooltip(screen, card, function()
			local lines = { "<b>" .. item.name .. "</b>", item.description }
			for k, v in pairs(item.stats or {}) do
				table.insert(lines, string.format('<font color="#9aa0b4">%s</font> %s', k, tostring(v)))
			end
			return table.concat(lines, "\n")
		end)
	end
	fitColumns()
end

UIKit.tabs(tabsHost, Catalog.Categories, function(name)
	category = name
	render()
end)
UIKit.search({ placeholder = "Search items", size = UDim2.new(0, 170, 1, 0), order = 1, parent = right, onChanged = function(text)
	query = text
	render()
end })
local sortBtn
sortBtn = UIKit.button({ text = "Sort: Featured", style = "secondary", size = UDim2.new(0, 130, 1, 0), order = 2, parent = right, textSize = 13, onClick = function()
	sortIndex = sortIndex % #SORTS + 1
	sortBtn.Text = "Sort: " .. SORTS[sortIndex]:gsub("Price: ", "")
	render()
end })

local function apply(d)
	if type(d) ~= "table" then
		return
	end
	local before = data.Coins
	data = d
	UIKit.countTo(coinLabel, before, d.Coins, 0.4)
	if win.IsOpen then
		render()
	end
end
dataChanged.OnClientEvent:Connect(apply)
task.spawn(function()
	apply(getData:InvokeServer())
end)

win.Frame:GetPropertyChangedSignal("Visible"):Connect(render)
UIKit.onOpen("Shop", function()
	render()
	win.Toggle()
end)
UIKit.bindKeys("AstraUI_Shop", { Enum.KeyCode.B, Enum.KeyCode.ButtonY }, function()
	render()
	win.Toggle()
end)
