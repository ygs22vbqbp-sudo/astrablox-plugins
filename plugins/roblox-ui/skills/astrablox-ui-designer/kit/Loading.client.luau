--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Loading screen (LocalScript, ReplicatedFirst.AstraUILoading)

	Shows at once (ReplicatedFirst runs before anything else), replaces Roblox's default loading screen, preloads the
	game's images and sounds with a progress bar driven by the real count, then fades out. A Skip button appears after
	8 seconds so a slow asset never traps the player. It can't use the AstraUI kit (that loads later), so it builds
	its few objects directly with the same colours.
]]
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ContentProvider = game:GetService("ContentProvider")
local TweenService = game:GetService("TweenService")

local GAME_NAME = "My Game" -- change me
local BG = Color3.fromRGB(14, 15, 20)
local ACCENT = Color3.fromRGB(124, 92, 255)

local player = Players.LocalPlayer
local gui = Instance.new("ScreenGui")
gui.Name = "AstraUILoading"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 100
gui.Parent = player:WaitForChild("PlayerGui")
ReplicatedFirst:RemoveDefaultLoadingScreen()

local root = Instance.new("CanvasGroup")
root.Size = UDim2.fromScale(1, 1)
root.BackgroundColor3 = BG
root.Parent = gui
local grad = Instance.new("UIGradient")
grad.Color = ColorSequence.new(Color3.fromRGB(26, 22, 48), BG)
grad.Rotation = 90
grad.Parent = root

local function label(text: string, size: number, y: number, weight: Enum.FontWeight, color: Color3)
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Position = UDim2.fromScale(0.5, y)
	l.Size = UDim2.new(0.8, 0, 0, size + 10)
	l.FontFace = Font.new("rbxasset://fonts/families/BuilderSans.json", weight)
	l.TextSize = size
	l.TextColor3 = color
	l.Text = text
	l.Parent = root
	return l
end
label(GAME_NAME, 46, 0.42, Enum.FontWeight.Heavy, Color3.new(1, 1, 1))
local status = label("Loading…", 16, 0.62, Enum.FontWeight.Medium, Color3.fromRGB(154, 160, 180))

local track = Instance.new("Frame")
track.AnchorPoint = Vector2.new(0.5, 0.5)
track.Position = UDim2.fromScale(0.5, 0.56)
track.Size = UDim2.new(0.36, 0, 0, 10)
track.BackgroundColor3 = Color3.fromRGB(30, 33, 48)
track.Parent = root
Instance.new("UICorner", track).CornerRadius = UDim.new(1, 0)
local fill = Instance.new("Frame")
fill.Size = UDim2.fromScale(0, 1)
fill.BackgroundColor3 = ACCENT
fill.Parent = track
Instance.new("UICorner", fill).CornerRadius = UDim.new(1, 0)
local sizeLimit = Instance.new("UISizeConstraint")
sizeLimit.MinSize = Vector2.new(220, 10)
sizeLimit.MaxSize = Vector2.new(520, 10)
sizeLimit.Parent = track

local skip = Instance.new("TextButton")
skip.AnchorPoint = Vector2.new(0.5, 0.5)
skip.Position = UDim2.fromScale(0.5, 0.72)
skip.Size = UDim2.fromOffset(140, 44)
skip.BackgroundColor3 = Color3.fromRGB(30, 33, 48)
skip.TextColor3 = Color3.new(1, 1, 1)
skip.FontFace = Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.Bold)
skip.TextSize = 16
skip.Text = "Skip"
skip.Visible = false
skip.Parent = root
Instance.new("UICorner", skip).CornerRadius = UDim.new(0, 10)

local finished = false
local function finish()
	if finished then
		return
	end
	finished = true
	local tw = TweenService:Create(root, TweenInfo.new(0.5, Enum.EasingStyle.Quint), { GroupTransparency = 1 })
	tw:Play()
	tw.Completed:Wait()
	gui:Destroy()
end
skip.Activated:Connect(finish)
task.delay(8, function()
	if not finished then
		skip.Visible = true
	end
end)

if not game:IsLoaded() then
	game.Loaded:Wait()
end
local assets = {}
for _, d in ipairs(game:GetDescendants()) do
	if d:IsA("ImageLabel") or d:IsA("ImageButton") or d:IsA("Decal") or d:IsA("Texture") or d:IsA("Sound") or d:IsA("MeshPart") then
		table.insert(assets, d)
	end
	if #assets >= 600 then
		break
	end
end
local total, done = math.max(1, #assets), 0
local BATCH = 20
for i = 1, #assets, BATCH do
	if finished then
		break
	end
	local batch = table.move(assets, i, math.min(i + BATCH - 1, #assets), 1, {})
	pcall(function()
		ContentProvider:PreloadAsync(batch)
	end)
	done += #batch
	status.Text = string.format("Loading %d%%", math.floor(done / total * 100))
	TweenService:Create(fill, TweenInfo.new(0.2), { Size = UDim2.fromScale(done / total, 1) }):Play()
end
status.Text = "Ready"
fill.Size = UDim2.fromScale(1, 1)
task.wait(0.3)
finish()
