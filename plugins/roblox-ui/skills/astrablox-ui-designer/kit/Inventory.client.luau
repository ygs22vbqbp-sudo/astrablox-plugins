--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Inventory (LocalScript, StarterPlayer.StarterPlayerScripts.AstraUI.Inventory)

	Everything the player owns in a searchable, sortable, filterable grid (rarity chips), a details panel with Equip,
	tooltips, and a three-slot hotbar under the grid: drag a card onto a slot (mouse or touch), or select a card and
	press 1, 2 or 3 (gamepad: select a card, then a slot). Equip and hotbar changes go to the server, which checks them.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local AstraUI = ReplicatedStorage:WaitForChild("AstraUI")
local UIKit = require(AstraUI:WaitForChild("UIKit"))
local Net = require(AstraUI:WaitForChild("Net"))
local Catalog = require(AstraUI:WaitForChild("Catalog"))
local T = UIKit.Theme

local equip = Net.func("AstraUI_Equip")
local setHotbar = Net.func("AstraUI_SetHotbar")
local dataChanged = Net.event("AstraUI_DataChanged")
local getData = Net.func("AstraUI_GetData")

local screen = UIKit.screen("InventoryGui", 20)
local win = UIKit.window(screen, { name = "Inventory", title = "Inventory", size = Vector2.new(820, 540) })

local data = { Owned = {}, Counts = {}, Equipped = {}, Hotbar = { "", "", "" } }
local query, rarity, sortIndex, selected = "", "All", 1, nil
local SORTS = { "Rarity", "Name", "Newest" }

-- layout: left = toolbar + grid + hotbar, right = details
local left = UIKit.new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(1, -236, 1, 0), Parent = win.Body })
local details = UIKit.new("Frame", { Name = "Details", BackgroundColor3 = T.Panel, AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 220, 1, 0), Parent = win.Body }, {
	UIKit.corner(T.Radius.L),
	UIKit.padding(T.Space.M),
	UIKit.list(Enum.FillDirection.Vertical, 8),
})
local toolbar = UIKit.new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 40), Parent = left }, {
	UIKit.list(Enum.FillDirection.Horizontal, T.Space.S),
})
local chips = UIKit.new("ScrollingFrame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 48), Size = UDim2.new(1, 0, 0, 32), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.X, ScrollBarThickness = 0, ScrollingDirection = Enum.ScrollingDirection.X, Parent = left }, {
	UIKit.list(Enum.FillDirection.Horizontal, 6),
})
local grid = UIKit.new("ScrollingFrame", { Name = "Grid", BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 90), Size = UDim2.new(1, 0, 1, -176), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 4, ScrollBarImageColor3 = T.Line, Parent = left }, {
	UIKit.padding(2, 2),
}) :: ScrollingFrame
UIKit.new("UIGridLayout", { CellPadding = UDim2.fromOffset(10, 10), CellSize = UDim2.fromOffset(104, 120), SortOrder = Enum.SortOrder.LayoutOrder, Parent = grid })
local emptyText = UIKit.text({ Text = "", TextColor3 = T.Dim, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.fromOffset(0, 150), Size = UDim2.new(1, 0, 0, 40), Visible = false, Parent = left })
local hotbar = UIKit.new("Frame", { Name = "Hotbar", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 76), Parent = left }, {
	UIKit.list(Enum.FillDirection.Horizontal, 10, Enum.HorizontalAlignment.Center, Enum.VerticalAlignment.Center),
})

local function owns(id: string): boolean
	return data.Owned[id] == true or (data.Counts[id] or 0) > 0
end
local function isEquipped(id: string): boolean
	for _, v in pairs(data.Equipped) do
		if v == id then
			return true
		end
	end
	return false
end

-- ---------------------------------------------------------------- hotbar slots
local slots: { Frame } = {}
local function assign(slot: number, id: string)
	local res = setHotbar:InvokeServer(slot, id)
	if type(res) == "table" and not res.ok and res.message then
		UIKit.toast(screen, res.message, "bad")
	end
end
for i = 1, 3 do
	local s = UIKit.button({ name = "Slot" .. i, text = "", style = "secondary", size = UDim2.fromOffset(64, 64), order = i, parent = hotbar, radius = T.Radius.L, onClick = function()
		if selected then
			assign(i, selected.id)
		elseif data.Hotbar[i] ~= "" then
			assign(i, "")
		end
	end })
	UIKit.text({ Name = "Num", Text = tostring(i), TextSize = 11, Weight = Enum.FontWeight.Bold, TextColor3 = T.Dim, Position = UDim2.fromOffset(-10, 2), Size = UDim2.fromOffset(12, 12), Parent = s })
	UIKit.text({ Name = "Item", Text = "", TextSize = 12, Weight = Enum.FontWeight.SemiBold, TextXAlignment = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1), Parent = s })
	slots[i] = s
end
local function renderHotbar()
	for i, s in ipairs(slots) do
		local id = data.Hotbar[i] or ""
		local item = id ~= "" and Catalog.get(id) or nil
		local label = s:FindFirstChild("Item") :: TextLabel
		label.Text = item and item.name or "Empty"
		label.TextColor3 = item and (T.Rarity[item.rarity] or T.Text) or T.Dim
	end
end

-- ---------------------------------------------------------------- details panel
local function renderDetails()
	for _, c in ipairs(details:GetChildren()) do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	if not selected then
		UIKit.text({ Text = "Pick an item to see it here.", TextColor3 = T.Dim, Size = UDim2.new(1, 0, 0, 40), Parent = details })
		return
	end
	local item = selected
	local color = T.Rarity[item.rarity] or T.Dim
	UIKit.text({ Text = item.name, TextSize = 18, Weight = Enum.FontWeight.Heavy, Size = UDim2.new(1, 0, 0, 24), LayoutOrder = 1, Parent = details })
	UIKit.text({ Text = item.rarity .. "  ·  " .. item.category, TextSize = 13, TextColor3 = color, Weight = Enum.FontWeight.Bold, Size = UDim2.new(1, 0, 0, 16), LayoutOrder = 2, Parent = details })
	UIKit.text({ Text = item.description, TextColor3 = T.Dim, TextSize = 14, AutomaticSize = Enum.AutomaticSize.Y, Size = UDim2.new(1, 0, 0, 0), LayoutOrder = 3, Parent = details })
	local order = 4
	for k, v in pairs(item.stats or {}) do
		local row = UIKit.new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 18), LayoutOrder = order, Parent = details })
		UIKit.text({ Text = k, TextSize = 13, TextColor3 = T.Dim, Size = UDim2.fromScale(0.6, 1), Parent = row })
		UIKit.text({ Text = tostring(v), TextSize = 13, Weight = Enum.FontWeight.Bold, TextXAlignment = Enum.TextXAlignment.Right, Size = UDim2.fromScale(0.4, 1), Position = UDim2.fromScale(0.6, 0), Parent = row })
		order += 1
	end
	if item.category == "Weapons" or item.category == "Pets" then
		local on = isEquipped(item.id)
		UIKit.button({ text = on and "Unequip" or "Equip", style = on and "secondary" or "primary", size = UDim2.new(1, 0, 0, T.TouchTarget), order = 50, parent = details, onClick = function()
			local res = equip:InvokeServer(item.id)
			if type(res) == "table" then
				UIKit.toast(screen, res.ok and ((res.equipped and "Equipped " or "Unequipped ") .. item.name) or (res.message or "That didn't work."), res.ok and "good" or "bad")
			end
		end })
	end
	UIKit.text({ Text = UIKit.inputMode() == "Touch" and "Drag it onto a hotbar slot." or "Drag it onto a hotbar slot, or press 1, 2 or 3.", TextSize = 12, TextColor3 = T.Dim, Size = UDim2.new(1, 0, 0, 30), LayoutOrder = 51, Parent = details })
end

-- ---------------------------------------------------------------- drag a card onto the hotbar
local ghost: Frame? = nil
local function slotAt(pos: Vector2): number?
	for i, s in ipairs(slots) do
		local p, sz = s.AbsolutePosition, s.AbsoluteSize
		if pos.X >= p.X and pos.X <= p.X + sz.X and pos.Y >= p.Y and pos.Y <= p.Y + sz.Y then
			return i
		end
	end
	return nil
end
local function startDrag(item, input: InputObject)
	local scale = (screen:FindFirstChild("Scale") :: UIScale).Scale
	local g = UIKit.new("Frame", { Name = "Ghost", BackgroundColor3 = T.Raised, Size = UDim2.fromOffset(90, 40), AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 80, Parent = screen }, {
		UIKit.corner(T.Radius.M),
		UIKit.stroke(T.Rarity[item.rarity] or T.Line, 1.5, 0),
	}) :: Frame
	UIKit.text({ Text = item.name, TextSize = 12, Weight = Enum.FontWeight.Bold, TextXAlignment = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1), ZIndex = 81, Parent = g })
	ghost = g
	local function move(pos: Vector3)
		g.Position = UDim2.fromOffset(pos.X / scale, pos.Y / scale)
	end
	move(input.Position)
	local moveConn, endConn
	moveConn = UserInputService.InputChanged:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.MouseMovement or i.UserInputType == Enum.UserInputType.Touch then
			move(i.Position)
		end
	end)
	endConn = UserInputService.InputEnded:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then
			moveConn:Disconnect()
			endConn:Disconnect()
			local slot = slotAt(Vector2.new(i.Position.X, i.Position.Y))
			g:Destroy()
			ghost = nil
			if slot then
				assign(slot, item.id)
			end
		end
	end)
end

-- ---------------------------------------------------------------- grid
local function render()
	for _, c in ipairs(grid:GetChildren()) do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	local list, q = {}, query:lower()
	for _, item in ipairs(Catalog.Items) do
		if owns(item.id) and (rarity == "All" or item.rarity == rarity) and (q == "" or item.name:lower():find(q, 1, true)) then
			table.insert(list, item)
		end
	end
	local by = SORTS[sortIndex]
	table.sort(list, function(a, b)
		if by == "Name" then
			return a.name < b.name
		elseif by == "Newest" then
			return a.order > b.order
		end
		local ra, rb = T.RarityOrder[a.rarity] or 0, T.RarityOrder[b.rarity] or 0
		if ra ~= rb then
			return ra > rb
		end
		return a.name < b.name
	end)
	emptyText.Visible = #list == 0
	emptyText.Text = next(data.Owned) and "Nothing matches. Clear the search or pick another rarity." or "Nothing here yet. Buy something in the Shop (B)."
	for i, item in ipairs(list) do
		local color = T.Rarity[item.rarity] or T.Dim
		local on = isEquipped(item.id)
		local card = UIKit.button({ name = item.id, text = "", style = "secondary", order = i, parent = grid, radius = T.Radius.L, onClick = function()
			selected = item
			renderDetails()
			render()
		end })
		card.Size = UDim2.fromScale(1, 1)
		if selected and selected.id == item.id then
			UIKit.stroke(T.Accent, 2, 0).Parent = card
		end
		UIKit.new("Frame", { BackgroundColor3 = color, Size = UDim2.new(1, 0, 0, 3), Parent = card }, { UIKit.corner(2) })
		UIKit.text({ Text = item.name:sub(1, 1), TextSize = 34, Weight = Enum.FontWeight.Heavy, TextColor3 = color, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.fromOffset(0, 10), Size = UDim2.new(1, 0, 0, 50), Parent = card })
		UIKit.text({ Text = item.name, TextSize = 13, Weight = Enum.FontWeight.Bold, TextXAlignment = Enum.TextXAlignment.Center, TextTruncate = Enum.TextTruncate.AtEnd, TextWrapped = false, Position = UDim2.new(0, 0, 1, -40), Size = UDim2.new(1, 0, 0, 16), Parent = card })
		local tag = on and "Equipped" or ((data.Counts[item.id] or 0) > 0 and ("x" .. data.Counts[item.id]) or item.rarity)
		UIKit.text({ Text = tag, TextSize = 11, Weight = Enum.FontWeight.SemiBold, TextColor3 = on and T.Good or color, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.new(0, 0, 1, -22), Size = UDim2.new(1, 0, 0, 14), Parent = card })
		UIKit.tooltip(screen, card, function()
			return "<b>" .. item.name .. "</b>\n" .. item.description
		end)
		card.InputBegan:Connect(function(input)
			if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
				local start = input.Position
				local moved
				moved = UserInputService.InputChanged:Connect(function(i)
					if (i.UserInputType == Enum.UserInputType.MouseMovement or i.UserInputType == Enum.UserInputType.Touch) and (i.Position - start).Magnitude > 12 and not ghost then
						moved:Disconnect()
						startDrag(item, i)
					end
				end)
				local up
				up = UserInputService.InputEnded:Connect(function(i)
					if i.UserInputType == input.UserInputType then
						moved:Disconnect()
						up:Disconnect()
					end
				end)
			end
		end)
	end
	renderHotbar()
end

-- toolbar
UIKit.search({ placeholder = "Search your items", size = UDim2.new(1, -150, 1, 0), order = 1, parent = toolbar, onChanged = function(t)
	query = t
	render()
end })
local sortBtn
sortBtn = UIKit.button({ text = "Sort: Rarity", style = "secondary", size = UDim2.new(0, 140, 1, 0), order = 2, parent = toolbar, textSize = 13, onClick = function()
	sortIndex = sortIndex % #SORTS + 1
	sortBtn.Text = "Sort: " .. SORTS[sortIndex]
	render()
end })
local chipButtons = {}
local function paintChips()
	for name, b in pairs(chipButtons) do
		local on = name == rarity
		b.BackgroundColor3 = on and (T.Rarity[name] or T.Accent) or T.Panel
		b.TextColor3 = on and Color3.new(0.06, 0.06, 0.09) or (T.Rarity[name] or T.Text)
	end
end
for i, name in ipairs({ "All", "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic" }) do
	chipButtons[name] = UIKit.button({ text = name, style = "secondary", size = UDim2.new(0, 0, 1, 0), autoWidth = true, order = i, parent = chips, radius = 999, textSize = 12, onClick = function()
		rarity = name
		paintChips()
		render()
	end })
end
paintChips()

-- 1 / 2 / 3 puts the selected item on a hotbar slot while the inventory is open
for i, key in ipairs({ Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three }) do
	UIKit.bindKeys("AstraUI_Hotbar" .. i, { key }, function()
		if win.IsOpen and selected then
			assign(i, selected.id)
		end
	end)
end

local function apply(d)
	if type(d) ~= "table" then
		return
	end
	data = d
	if selected and not owns(selected.id) then
		selected = nil
	end
	if win.IsOpen then
		render()
		renderDetails()
	end
end
dataChanged.OnClientEvent:Connect(apply)
task.spawn(function()
	apply(getData:InvokeServer())
end)

local function toggle()
	render()
	renderDetails()
	win.Toggle()
end
UIKit.onOpen("Inventory", toggle)
UIKit.bindKeys("AstraUI_Inventory", { Enum.KeyCode.G, Enum.KeyCode.ButtonX }, toggle)
