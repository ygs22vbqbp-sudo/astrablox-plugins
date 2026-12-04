--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Main menu (LocalScript, StarterPlayer.StarterPlayerScripts.AstraUI.MainMenu)

	A title screen over a slowly orbiting camera, with Play, Shop, Settings and Credits. While it is open the HUD is
	hidden and the character can't move; Play hands control back. Turn it off by deleting this script.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local AstraUI = ReplicatedStorage:WaitForChild("AstraUI")
local UIKit = require(AstraUI:WaitForChild("UIKit"))
local T = UIKit.Theme
local player = Players.LocalPlayer

local GAME_NAME = "My Game" -- change me
local TAGLINE = "Build, battle, collect."
local CREDITS = { "Made with AstraBlox", "Design and scripting: You" }

local screen = UIKit.screen("MainMenu", 40)
local root = UIKit.new("CanvasGroup", { Name = "Root", BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.35, Size = UDim2.fromScale(1, 1), Parent = screen }, {
	UIKit.gradient(Color3.fromRGB(10, 8, 24), Color3.fromRGB(0, 0, 0), 0),
}) :: CanvasGroup
local column = UIKit.new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 72, 0.5, 0), Size = UDim2.fromOffset(360, 420), Parent = root }, {
	UIKit.list(Enum.FillDirection.Vertical, 12),
})
UIKit.text({ Text = GAME_NAME, TextSize = 56, Weight = Enum.FontWeight.Heavy, Size = UDim2.new(1, 0, 0, 64), TextWrapped = false, LayoutOrder = 1, Parent = column })
UIKit.text({ Text = TAGLINE, TextSize = 18, TextColor3 = T.Dim, Size = UDim2.new(1, 0, 0, 28), LayoutOrder = 2, Parent = column })
UIKit.new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 16), LayoutOrder = 3, Parent = column })

local orbit: RBXScriptConnection? = nil
local function setPlaying(playing: boolean)
	local hud = player.PlayerGui:FindFirstChild("HUD")
	if hud then
		(hud :: ScreenGui).Enabled = playing
	end
	local cam = workspace.CurrentCamera
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.WalkSpeed = playing and 16 or 0
		hum.JumpPower = playing and 50 or 0
	end
	if playing then
		if orbit then
			orbit:Disconnect()
			orbit = nil
		end
		cam.CameraType = Enum.CameraType.Custom
	else
		cam.CameraType = Enum.CameraType.Scriptable
		local center = (char and char:GetPivot().Position) or Vector3.zero
		local a = 0
		orbit = RunService.RenderStepped:Connect(function(dt)
			a += dt * (UIKit.ReduceMotion and 0 or 0.06)
			cam.CFrame = CFrame.lookAt(center + Vector3.new(math.cos(a) * 60, 28, math.sin(a) * 60), center)
		end)
	end
end

local creditsWin = UIKit.window(screen, { name = "Credits", title = "Credits", size = Vector2.new(420, 300) })
for i, line in ipairs(CREDITS) do
	UIKit.text({ Text = line, TextSize = 16, Position = UDim2.fromOffset(0, (i - 1) * 28), Size = UDim2.new(1, 0, 0, 24), Parent = creditsWin.Body })
end

local function play()
	UIKit.tween(root, { GroupTransparency = 1 }, T.Motion.Slow)
	task.delay(T.Motion.Slow, function()
		root.Visible = false
	end)
	setPlaying(true)
end
UIKit.button({ text = "Play", style = "primary", size = UDim2.new(1, 0, 0, 56), order = 4, parent = column, textSize = 20, onClick = play })
UIKit.button({ text = "Shop", style = "secondary", size = UDim2.new(1, 0, 0, 48), order = 5, parent = column, onClick = function()
	UIKit.open("Shop")
end })
UIKit.button({ text = "Settings", style = "secondary", size = UDim2.new(1, 0, 0, 48), order = 6, parent = column, onClick = function()
	UIKit.open("Settings")
end })
UIKit.button({ text = "Credits", style = "ghost", size = UDim2.new(1, 0, 0, 44), order = 7, parent = column, onClick = creditsWin.Open })

-- phones: the column takes most of the width, centred
local function layout()
	local touch = UIKit.inputMode() == "Touch"
	column.AnchorPoint = touch and Vector2.new(0.5, 0.5) or Vector2.new(0, 0.5)
	column.Position = touch and UDim2.fromScale(0.5, 0.5) or UDim2.new(0, 72, 0.5, 0)
end
layout()
UIKit.onInputMode(layout)

local function start(char: Model?)
	if char then
		char:WaitForChild("Humanoid", 10)
	end
	if root.Visible then
		setPlaying(false)
	end
end
start(player.Character)
player.CharacterAdded:Connect(start)
if UIKit.inputMode() == "Gamepad" then
	task.defer(function()
		game:GetService("GuiService").SelectedObject = column:FindFirstChildWhichIsA("TextButton")
	end)
end
