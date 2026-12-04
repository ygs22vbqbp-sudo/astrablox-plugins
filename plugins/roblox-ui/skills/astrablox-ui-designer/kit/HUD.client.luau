--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI HUD (LocalScript, StarterPlayer.StarterPlayerScripts.AstraUI.HUD)

	Top left: health (from the Humanoid), stamina (the character's "Stamina" / "MaxStamina" attributes, shown only
	when the game sets them) and level + XP (player attributes Level / XP / XPToNext, set by PlayerData).
	Top right: coins, counting up when they change. Right side: Shop, Inventory and Settings buttons with their keys.
	Toasts from the server (AstraUI_Notify) appear at the top. Kept clear of the Roblox menu (top left inset) and the
	mobile thumbstick and jump button (bottom corners).
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local AstraUI = ReplicatedStorage:WaitForChild("AstraUI")
local UIKit = require(AstraUI:WaitForChild("UIKit"))
local Net = require(AstraUI:WaitForChild("Net"))
local T = UIKit.Theme
local player = Players.LocalPlayer

local screen = UIKit.screen("HUD", 5)
local notify = Net.event("AstraUI_Notify")
local dataChanged = Net.event("AstraUI_DataChanged")

-- ---------------------------------------------------------------- stats card
local card = UIKit.new("Frame", { Name = "Stats", BackgroundColor3 = T.Bg, BackgroundTransparency = 0.15, Position = UDim2.fromOffset(16, 16), Size = UDim2.fromOffset(280, 0), AutomaticSize = Enum.AutomaticSize.Y, Parent = screen }, {
	UIKit.corner(T.Radius.L),
	UIKit.stroke(T.Line, 1, 0.2),
	UIKit.padding(T.Space.M),
	UIKit.list(Enum.FillDirection.Vertical, 8),
})
local function barRow(name: string, color: Color3, order: number)
	local row = UIKit.new("Frame", { Name = name, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 18), LayoutOrder = order, Parent = card })
	UIKit.text({ Text = name, TextSize = 12, Weight = Enum.FontWeight.Bold, TextColor3 = T.Dim, Size = UDim2.new(0, 62, 1, 0), Parent = row })
	local bar = UIKit.progress({ color = color, size = UDim2.new(1, -66, 0, 14), position = UDim2.new(0, 66, 0.5, -7), parent = row, showText = true })
	return row, bar
end
local levelText = UIKit.text({ Name = "Level", Text = "Level 1", TextSize = 16, Weight = Enum.FontWeight.Heavy, Size = UDim2.new(1, 0, 0, 20), LayoutOrder = 0, Parent = card })
local _, health = barRow("Health", T.Good, 1)
local staminaRow, stamina = barRow("Stamina", T.Accent2, 2)
local _, xp = barRow("XP", T.Accent, 3)
staminaRow.Visible = false

local function bindCharacter(char: Model)
	local hum = char:WaitForChild("Humanoid", 10) :: Humanoid?
	if not hum then
		return
	end
	local function hp()
		health.Set(hum.Health, hum.MaxHealth)
	end
	hp()
	hum.HealthChanged:Connect(hp)
	hum:GetPropertyChangedSignal("MaxHealth"):Connect(hp)
	local function st()
		local s, m = char:GetAttribute("Stamina"), char:GetAttribute("MaxStamina")
		staminaRow.Visible = type(s) == "number" and type(m) == "number"
		if staminaRow.Visible then
			stamina.Set(s, m)
		end
	end
	st()
	char:GetAttributeChangedSignal("Stamina"):Connect(st)
	char:GetAttributeChangedSignal("MaxStamina"):Connect(st)
end
if player.Character then
	task.spawn(bindCharacter, player.Character)
end
player.CharacterAdded:Connect(bindCharacter)

local lastLevel = player:GetAttribute("Level") or 1
local function levelXp()
	local lv, x, need = player:GetAttribute("Level") or 1, player:GetAttribute("XP") or 0, player:GetAttribute("XPToNext") or 100
	levelText.Text = "Level " .. lv
	xp.Set(x, need)
	if lv > lastLevel then
		UIKit.toast(screen, "Level up! You're level " .. lv .. ".", "good", 4)
	end
	lastLevel = lv
end
for _, a in ipairs({ "Level", "XP", "XPToNext" }) do
	player:GetAttributeChangedSignal(a):Connect(levelXp)
end
levelXp()

-- ---------------------------------------------------------------- coins (top right)
local coinPill = UIKit.new("Frame", { Name = "CoinPill", BackgroundColor3 = T.Bg, BackgroundTransparency = 0.15, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 16), Size = UDim2.fromOffset(0, 44), AutomaticSize = Enum.AutomaticSize.X, Parent = screen }, {
	UIKit.corner(999),
	UIKit.stroke(T.Coin, 1.5, 0.35),
	UIKit.padding(0, T.Space.L),
	UIKit.list(Enum.FillDirection.Horizontal, 0, Enum.HorizontalAlignment.Center, Enum.VerticalAlignment.Center),
})
local coinLabel = UIKit.coins(coinPill, 0, 24)
local coins = 0
local function setCoins(n: number)
	if n ~= coins then
		local scale = coinPill:FindFirstChildOfClass("UIScale") or UIKit.new("UIScale", { Parent = coinPill })
		UIKit.countTo(coinLabel, coins, n, 0.5)
		if n > coins then
			local us = scale :: UIScale
			us.Scale = 1.08
			UIKit.tween(scale, { Scale = 1 }, 0.3, Enum.EasingStyle.Back)
		end
		coins = n
	end
end
dataChanged.OnClientEvent:Connect(function(d)
	if type(d) == "table" and type(d.Coins) == "number" then
		setCoins(d.Coins)
	end
end)
task.spawn(function()
	local ls = player:WaitForChild("leaderstats", 30)
	local c = ls and ls:WaitForChild("Coins", 10)
	if c then
		local iv = c :: IntValue
		setCoins(iv.Value)
		iv.Changed:Connect(function(v)
			setCoins(v)
		end)
	end
end)

-- ---------------------------------------------------------------- side buttons (right edge, above the jump button)
local side = UIKit.new("Frame", { Name = "SideButtons", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -16, 0.45, 0), Size = UDim2.fromOffset(64, 0), AutomaticSize = Enum.AutomaticSize.Y, Parent = screen }, {
	UIKit.list(Enum.FillDirection.Vertical, 10, Enum.HorizontalAlignment.Right),
})
local keyHints = {}
local function sideButton(label: string, key: string, pad: string, order: number)
	local b = UIKit.button({ name = label, text = label, style = "secondary", size = UDim2.fromOffset(64, 64), order = order, parent = side, textSize = 13, radius = T.Radius.L, onClick = function()
		UIKit.open(label)
	end })
	local hint = UIKit.text({ Name = "Key", Text = key, TextSize = 11, Weight = Enum.FontWeight.Bold, TextColor3 = T.Dim, TextXAlignment = Enum.TextXAlignment.Center, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -2), Size = UDim2.new(1, 0, 0, 12), Parent = b })
	keyHints[hint] = { key, pad }
	return b
end
sideButton("Shop", "B", "Y", 1)
sideButton("Inventory", "G", "X", 2)
sideButton("Settings", "P", "Menu", 3)
local function showHints(mode: string)
	for hint, keys in pairs(keyHints) do
		hint.Visible = mode ~= "Touch"
		hint.Text = mode == "Gamepad" and keys[2] or keys[1]
	end
end
showHints(UIKit.inputMode())
UIKit.onInputMode(showHints)

-- ---------------------------------------------------------------- server toasts
notify.OnClientEvent:Connect(function(message, kind)
	if type(message) == "string" then
		UIKit.toast(screen, message:sub(1, 120), type(kind) == "string" and kind or nil)
	end
end)
