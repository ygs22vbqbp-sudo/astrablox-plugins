--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Settings (LocalScript, StarterPlayer.StarterPlayerScripts.AstraUI.Settings)

	Audio (music and effects volume through SoundGroups named Music and Sfx in SoundService), interface size, reduce
	motion and tips, with a Controls tab that shows the keys for the current device. Changes apply at once and are
	saved on the server a moment after the last change. Opens from the HUD, P, or the gamepad Menu button.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local AstraUI = ReplicatedStorage:WaitForChild("AstraUI")
local UIKit = require(AstraUI:WaitForChild("UIKit"))
local Net = require(AstraUI:WaitForChild("Net"))
local T = UIKit.Theme

local saveRemote = Net.func("AstraUI_SaveSettings")
local dataChanged = Net.event("AstraUI_DataChanged")
local getData = Net.func("AstraUI_GetData")

local screen = UIKit.screen("SettingsGui", 30)
local win = UIKit.window(screen, { name = "Settings", title = "Settings", size = Vector2.new(560, 460) })

local settings = { Music = 0.5, Sfx = 0.8, UiScale = 1, ReduceMotion = false, ShowTips = true }
local function group(name: string): SoundGroup
	local g = SoundService:FindFirstChild(name)
	if not g then
		g = Instance.new("SoundGroup")
		g.Name = name
		g.Parent = SoundService
	end
	return g :: SoundGroup
end
local function applyLocal()
	group("Music").Volume = settings.Music
	group("Sfx").Volume = settings.Sfx
	UIKit.ReduceMotion = settings.ReduceMotion
	UIKit.setUserScale(settings.UiScale)
end

local pending = 0
local function changed()
	applyLocal()
	pending += 1
	local mine = pending
	task.delay(0.8, function()
		if mine == pending then
			local res = saveRemote:InvokeServer(settings)
			if type(res) == "table" and not res.ok and res.message then
				UIKit.toast(screen, res.message, "bad")
			end
		end
	end)
end

local pages = {}
local tabsHost = UIKit.new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 40), Parent = win.Body })
local function page(name: string)
	local p = UIKit.new("ScrollingFrame", { Name = name, BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 52), Size = UDim2.new(1, 0, 1, -52), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 4, ScrollBarImageColor3 = T.Line, Visible = false, Parent = win.Body }, {
		UIKit.list(Enum.FillDirection.Vertical, 4),
		UIKit.padding(0, 2),
	})
	pages[name] = p
	return p
end
local audio, display, controls = page("Audio"), page("Display"), page("Controls")

local controlsList = {}
local music = UIKit.slider({ label = "Music", value = settings.Music, parent = audio, order = 1, onChanged = function(v)
	settings.Music = v
	changed()
end })
local sfx = UIKit.slider({ label = "Effects", value = settings.Sfx, parent = audio, order = 2, onChanged = function(v)
	settings.Sfx = v
	changed()
end })
local uiScale = UIKit.slider({ label = "Interface size", min = 0.7, max = 1.3, step = 0.05, value = settings.UiScale, parent = display, order = 1, format = function(v)
	return string.format("%d%%", math.floor(v * 100 + 0.5))
end, onChanged = function(v)
	settings.UiScale = v
	changed()
end })
local motion = UIKit.toggle({ label = "Reduce motion", value = settings.ReduceMotion, parent = display, order = 2, onChanged = function(v)
	settings.ReduceMotion = v
	changed()
end })
local tips = UIKit.toggle({ label = "Show tips", value = settings.ShowTips, parent = display, order = 3, onChanged = function(v)
	settings.ShowTips = v
	changed()
end })

local CONTROLS = {
	{ "Shop", "B", "Y" },
	{ "Inventory", "G", "X" },
	{ "Settings", "P", "Menu" },
	{ "Close a window", "Esc", "B" },
	{ "Hotbar slot", "1 / 2 / 3", "Select, then a slot" },
}
local function renderControls()
	for _, c in ipairs(controlsList) do
		c:Destroy()
	end
	table.clear(controlsList)
	local mode = UIKit.inputMode()
	for i, row in ipairs(CONTROLS) do
		local r = UIKit.new("Frame", { BackgroundColor3 = T.Panel, Size = UDim2.new(1, 0, 0, 40), LayoutOrder = i, Parent = controls }, {
			UIKit.corner(T.Radius.M),
			UIKit.padding(0, T.Space.M),
		})
		UIKit.text({ Text = row[1], TextSize = 15, Size = UDim2.fromScale(0.6, 1), Parent = r })
		UIKit.text({ Text = mode == "Gamepad" and row[3] or (mode == "Touch" and "Tap the button" or row[2]), TextSize = 14, Weight = Enum.FontWeight.Bold, TextColor3 = T.Accent2, TextXAlignment = Enum.TextXAlignment.Right, Position = UDim2.fromScale(0.6, 0), Size = UDim2.fromScale(0.4, 1), Parent = r })
		table.insert(controlsList, r)
	end
end
renderControls()
UIKit.onInputMode(renderControls)

UIKit.tabs(tabsHost, { "Audio", "Display", "Controls" }, function(name)
	for n, p in pairs(pages) do
		p.Visible = n == name
	end
end)
audio.Visible = true

local loaded = false
local function apply(d)
	if type(d) ~= "table" or type(d.Settings) ~= "table" then
		return
	end
	for k, v in pairs(d.Settings) do
		settings[k] = v
	end
	if not loaded or not win.IsOpen then
		music.Set(settings.Music, false)
		sfx.Set(settings.Sfx, false)
		uiScale.Set(settings.UiScale, false)
		motion.Set(settings.ReduceMotion == true, false)
		tips.Set(settings.ShowTips ~= false, false)
		applyLocal()
	end
	loaded = true
end
dataChanged.OnClientEvent:Connect(apply)
task.spawn(function()
	apply(getData:InvokeServer())
end)

UIKit.onOpen("Settings", win.Toggle)
UIKit.bindKeys("AstraUI_Settings", { Enum.KeyCode.P, Enum.KeyCode.ButtonSelect }, win.Toggle)
