--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI kit (ModuleScript, ReplicatedStorage.AstraUI.UIKit)

	One design system and the components every screen is built from, so all menus look and behave the same:
	theme tokens, a responsive ScreenGui, buttons with hover/press/selection states, windows that open and close
	with a tween (Escape / ButtonB closes them), tabs, progress bars, toasts, tooltips, confirm dialogs, search boxes,
	sliders and toggles. Works with mouse, touch and gamepad. Everything a component connects is cleaned up through
	a Maid when it is destroyed.

	local UIKit = require(ReplicatedStorage.AstraUI.UIKit)
	local screen = UIKit.screen("ShopGui")
	local win = UIKit.window(screen, { title = "Shop", size = Vector2.new(720, 480) })
	UIKit.button({ text = "Buy", style = "primary", parent = win.Body, onClick = function() ... end })
]]

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local ContextActionService = game:GetService("ContextActionService")
local RunService = game:GetService("RunService")

local UIKit = {}

-- Theme tokens: change these to re-skin every screen at once.
UIKit.Theme = {
	Bg = Color3.fromRGB(14, 15, 20), -- window body
	Panel = Color3.fromRGB(22, 24, 33), -- cards, inputs
	Raised = Color3.fromRGB(30, 33, 48), -- hover, selected
	Line = Color3.fromRGB(46, 50, 68), -- strokes
	Text = Color3.fromRGB(244, 245, 250),
	Dim = Color3.fromRGB(154, 160, 180),
	Accent = Color3.fromRGB(124, 92, 255),
	Accent2 = Color3.fromRGB(56, 189, 248),
	Good = Color3.fromRGB(52, 211, 153),
	Warn = Color3.fromRGB(251, 191, 36),
	Bad = Color3.fromRGB(248, 113, 113),
	Coin = Color3.fromRGB(255, 200, 61),
	Rarity = {
		Common = Color3.fromRGB(154, 160, 180),
		Uncommon = Color3.fromRGB(52, 211, 153),
		Rare = Color3.fromRGB(56, 189, 248),
		Epic = Color3.fromRGB(167, 139, 250),
		Legendary = Color3.fromRGB(251, 191, 36),
		Mythic = Color3.fromRGB(244, 114, 182),
	},
	RarityOrder = { Common = 1, Uncommon = 2, Rare = 3, Epic = 4, Legendary = 5, Mythic = 6 },
	Radius = { S = 6, M = 10, L = 14, XL = 20 },
	Space = { XS = 4, S = 8, M = 12, L = 16, XL = 24 },
	Text_ = { Caption = 12, Body = 15, Label = 16, Title = 20, Display = 28 },
	Motion = { Fast = 0.12, Base = 0.2, Slow = 0.35 },
	TouchTarget = 44, -- smallest tap size in pixels
}
local T = UIKit.Theme

-- Settings the Settings screen changes at run time.
UIKit.ReduceMotion = false
UIKit.UserScale = 1

-- ---------------------------------------------------------------- basics
function UIKit.font(weight: Enum.FontWeight?): Font
	return Font.new("rbxasset://fonts/families/BuilderSans.json", weight or Enum.FontWeight.Medium)
end

function UIKit.new(className: string, props: { [string]: any }?, children: { Instance }?): Instance
	local inst = Instance.new(className)
	local parent = nil
	for k, v in pairs(props or {}) do
		if k == "Parent" then
			parent = v
		else
			(inst :: any)[k] = v
		end
	end
	for _, child in ipairs(children or {}) do
		child.Parent = inst
	end
	if parent then
		inst.Parent = parent
	end
	return inst
end
local new = UIKit.new

function UIKit.corner(radius: number?): UICorner
	return new("UICorner", { CornerRadius = UDim.new(0, radius or T.Radius.M) }) :: UICorner
end

function UIKit.stroke(color: Color3?, thickness: number?, transparency: number?): UIStroke
	return new("UIStroke", {
		Color = color or T.Line,
		Thickness = thickness or 1,
		Transparency = transparency or 0,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
	}) :: UIStroke
end

function UIKit.padding(all: number, horizontal: number?): UIPadding
	local h = horizontal or all
	return new("UIPadding", {
		PaddingTop = UDim.new(0, all),
		PaddingBottom = UDim.new(0, all),
		PaddingLeft = UDim.new(0, h),
		PaddingRight = UDim.new(0, h),
	}) :: UIPadding
end

function UIKit.list(direction: Enum.FillDirection?, gap: number?, hAlign: Enum.HorizontalAlignment?, vAlign: Enum.VerticalAlignment?): UIListLayout
	return new("UIListLayout", {
		FillDirection = direction or Enum.FillDirection.Vertical,
		Padding = UDim.new(0, gap or T.Space.S),
		HorizontalAlignment = hAlign or Enum.HorizontalAlignment.Left,
		VerticalAlignment = vAlign or Enum.VerticalAlignment.Top,
		SortOrder = Enum.SortOrder.LayoutOrder,
	}) :: UIListLayout
end

function UIKit.gradient(top: Color3, bottom: Color3, rotation: number?): UIGradient
	return new("UIGradient", { Color = ColorSequence.new(top, bottom), Rotation = rotation or 90 }) :: UIGradient
end

function UIKit.text(props: { [string]: any }): TextLabel
	local p = {
		BackgroundTransparency = 1,
		FontFace = UIKit.font(props.Weight),
		TextColor3 = T.Text,
		TextSize = T.Text_.Body,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextWrapped = true,
		AutomaticSize = Enum.AutomaticSize.None,
	}
	for k, v in pairs(props) do
		if k ~= "Weight" then
			p[k] = v
		end
	end
	return new("TextLabel", p) :: TextLabel
end

function UIKit.tween(inst: Instance, goal: { [string]: any }, duration: number?, style: Enum.EasingStyle?, direction: Enum.EasingDirection?): Tween?
	if UIKit.ReduceMotion then
		for k, v in pairs(goal) do
			(inst :: any)[k] = v
		end
		return nil
	end
	local tw = TweenService:Create(inst, TweenInfo.new(duration or T.Motion.Base, style or Enum.EasingStyle.Quint, direction or Enum.EasingDirection.Out), goal)
	tw:Play()
	return tw
end

function UIKit.formatNumber(n: number): string
	local a = math.abs(n)
	if a >= 1e9 then
		return string.format("%.1fB", n / 1e9):gsub("%.0B", "B")
	elseif a >= 1e6 then
		return string.format("%.1fM", n / 1e6):gsub("%.0M", "M")
	elseif a >= 1e4 then
		return string.format("%.1fK", n / 1e3):gsub("%.0K", "K")
	end
	local s = tostring(math.floor(n))
	local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return (out:gsub("^,", ""))
end

-- ---------------------------------------------------------------- Maid: everything a screen connects, cleaned once
local Maid = {}
Maid.__index = Maid
function Maid.new()
	return setmetatable({ _items = {} }, Maid)
end
function Maid:Give(item: any)
	table.insert(self._items, item)
	return item
end
function Maid:Clean()
	for i = #self._items, 1, -1 do
		local item = self._items[i]
		if typeof(item) == "RBXScriptConnection" then
			item:Disconnect()
		elseif typeof(item) == "Instance" then
			item:Destroy()
		elseif type(item) == "function" then
			task.spawn(item)
		elseif type(item) == "table" and type(item.Destroy) == "function" then
			item:Destroy()
		end
		self._items[i] = nil
	end
end
UIKit.Maid = Maid

-- ---------------------------------------------------------------- input mode (Keyboard, Touch, Gamepad)
local modeChanged = Instance.new("BindableEvent")
local currentMode = "Keyboard"
local function modeFor(t: Enum.UserInputType): string?
	if t == Enum.UserInputType.Touch then
		return "Touch"
	elseif t.Name:match("^Gamepad") then
		return "Gamepad"
	elseif t == Enum.UserInputType.Keyboard or t.Name:match("^Mouse") then
		return "Keyboard"
	end
	return nil
end
if RunService:IsClient() then
	currentMode = modeFor(UserInputService:GetLastInputType()) or (UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled and "Touch" or "Keyboard")
	UserInputService.LastInputTypeChanged:Connect(function(t)
		local m = modeFor(t)
		if m and m ~= currentMode then
			currentMode = m
			modeChanged:Fire(m)
		end
	end)
end
function UIKit.inputMode(): string
	return currentMode
end
function UIKit.onInputMode(fn: (string) -> ()): RBXScriptConnection
	return modeChanged.Event:Connect(fn)
end

-- ---------------------------------------------------------------- responsive ScreenGui
-- Designed at 1280 x 720. UIScale keeps everything the same relative size on phones, tablets, PCs and TVs, inside
-- readable limits, times the player's own UI size setting.
local screens: { ScreenGui } = {}
local function rescale(gui: ScreenGui)
	local scale = gui:FindFirstChild("Scale") :: UIScale?
	local cam = workspace.CurrentCamera
	if not scale or not cam then
		return
	end
	local vp = cam.ViewportSize
	local s = math.min(vp.X / 1280, vp.Y / 720)
	local minS = UserInputService.TouchEnabled and 0.62 or 0.75
	scale.Scale = math.clamp(s, minS, 1.35) * UIKit.UserScale
end
function UIKit.screen(name: string, displayOrder: number?): ScreenGui
	local player = Players.LocalPlayer
	local gui = new("ScreenGui", {
		Name = name,
		ResetOnSpawn = false,
		IgnoreGuiInset = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
		DisplayOrder = displayOrder or 10,
		ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets,
	}, { new("UIScale", { Name = "Scale" }) }) :: ScreenGui
	gui.Parent = player:WaitForChild("PlayerGui")
	table.insert(screens, gui)
	rescale(gui)
	return gui
end
function UIKit.setUserScale(s: number)
	UIKit.UserScale = math.clamp(s, 0.7, 1.3)
	for _, gui in ipairs(screens) do
		rescale(gui)
	end
end
if RunService:IsClient() then
	local function hook(cam: Camera?)
		if cam then
			cam:GetPropertyChangedSignal("ViewportSize"):Connect(function()
				for _, gui in ipairs(screens) do
					rescale(gui)
				end
			end)
		end
	end
	hook(workspace.CurrentCamera)
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function()
		hook(workspace.CurrentCamera)
	end)
end

-- ---------------------------------------------------------------- buttons
-- style: "primary" | "secondary" | "ghost" | "danger" | "good". Hover lifts, press squashes, gamepad selection rings.
local STYLES = {
	primary = { bg = T.Accent, bg2 = Color3.fromRGB(98, 70, 230), text = Color3.new(1, 1, 1), stroke = nil },
	secondary = { bg = T.Panel, bg2 = T.Panel, text = T.Text, stroke = T.Line },
	ghost = { bg = T.Bg, bg2 = T.Bg, text = T.Dim, stroke = nil, transparent = true },
	danger = { bg = Color3.fromRGB(200, 60, 72), bg2 = Color3.fromRGB(170, 44, 58), text = Color3.new(1, 1, 1), stroke = nil },
	good = { bg = Color3.fromRGB(32, 170, 120), bg2 = Color3.fromRGB(22, 140, 100), text = Color3.new(1, 1, 1), stroke = nil },
}
function UIKit.selectionRing(): Frame
	return new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, {
		UIKit.corner(T.Radius.M),
		UIKit.stroke(T.Accent2, 2.5, 0),
	}) :: Frame
end
function UIKit.button(opts: { [string]: any }): TextButton
	local st = STYLES[opts.style or "secondary"] or STYLES.secondary
	local b = new("TextButton", {
		Name = opts.name or "Button",
		AutoButtonColor = false,
		Text = opts.text or "",
		FontFace = UIKit.font(Enum.FontWeight.Bold),
		TextSize = opts.textSize or T.Text_.Label,
		TextColor3 = st.text,
		BackgroundColor3 = st.bg,
		BackgroundTransparency = st.transparent and 1 or 0,
		Size = opts.size or UDim2.new(0, 140, 0, T.TouchTarget),
		Position = opts.position,
		AnchorPoint = opts.anchor,
		LayoutOrder = opts.order or 0,
		Selectable = true,
		SelectionImageObject = UIKit.selectionRing(),
		AutomaticSize = opts.autoWidth and Enum.AutomaticSize.X or Enum.AutomaticSize.None,
		Parent = opts.parent,
	}, {
		UIKit.corner(opts.radius or T.Radius.M),
		UIKit.gradient(Color3.new(1, 1, 1), Color3.new(0.86, 0.86, 0.9)),
		new("UIScale", { Name = "Press" }),
		UIKit.padding(0, T.Space.L),
	}) :: TextButton
	if st.stroke then
		UIKit.stroke(st.stroke, 1, 0).Parent = b
	end
	if opts.icon then
		new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = opts.icon, Size = UDim2.fromOffset(20, 20), AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 0, 0.5, 0), Parent = b })
	end
	local press = b:FindFirstChild("Press") :: UIScale
	local hovering = false
	local function disabled(): boolean
		return b:GetAttribute("Disabled") == true
	end
	local function paint()
		local d = disabled()
		b.TextTransparency = d and 0.45 or 0
		b.BackgroundColor3 = d and T.Panel or (hovering and st.bg2 or st.bg)
	end
	b.MouseEnter:Connect(function()
		hovering = true
		paint()
		if not disabled() then
			UIKit.tween(press, { Scale = 1.03 }, T.Motion.Fast)
		end
	end)
	b.MouseLeave:Connect(function()
		hovering = false
		paint()
		UIKit.tween(press, { Scale = 1 }, T.Motion.Fast)
	end)
	b.SelectionGained:Connect(function()
		hovering = true
		paint()
	end)
	b.SelectionLost:Connect(function()
		hovering = false
		paint()
	end)
	b.MouseButton1Down:Connect(function()
		if not disabled() then
			UIKit.tween(press, { Scale = 0.96 }, 0.06)
		end
	end)
	b.MouseButton1Up:Connect(function()
		UIKit.tween(press, { Scale = hovering and 1.03 or 1 }, T.Motion.Fast)
	end)
	b:GetAttributeChangedSignal("Disabled"):Connect(paint)
	if opts.onClick then
		b.Activated:Connect(function()
			if not disabled() then
				opts.onClick()
			end
		end)
	end
	paint()
	return b
end

-- ---------------------------------------------------------------- windows
-- A centred panel over a dimmed backdrop. Open() slides it up and fades it in; Close() (the X, Escape, ButtonB or a
-- click on the backdrop) reverses it. On a gamepad the first button is selected when it opens.
function UIKit.window(screen: ScreenGui, opts: { [string]: any })
	local size: Vector2 = opts.size or Vector2.new(720, 480)
	local backdrop = new("TextButton", {
		Name = (opts.name or opts.title or "Window") .. "Backdrop",
		Text = "",
		AutoButtonColor = false,
		BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Visible = false,
		ZIndex = 20,
		Selectable = false,
		Parent = screen,
	}) :: TextButton
	local frame = new("CanvasGroup", {
		Name = opts.name or opts.title or "Window",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.52),
		Size = UDim2.fromOffset(size.X, size.Y),
		BackgroundColor3 = T.Bg,
		GroupTransparency = 1,
		ZIndex = 21,
		Parent = backdrop,
	}, {
		UIKit.corner(T.Radius.XL),
		UIKit.stroke(T.Line, 1, 0),
		new("UISizeConstraint", { MaxSize = Vector2.new(size.X, size.Y), MinSize = Vector2.new(math.min(320, size.X), math.min(240, size.Y)) }),
	}) :: CanvasGroup
	-- on narrow screens the window takes 94% of the width/height instead of overflowing
	local function fit()
		local cam = workspace.CurrentCamera
		local scale = screen:FindFirstChild("Scale") :: UIScale?
		if not cam then
			return
		end
		local s = scale and scale.Scale or 1
		local vp = cam.ViewportSize / s
		frame.Size = UDim2.fromOffset(math.min(size.X, vp.X * 0.94), math.min(size.Y, vp.Y * 0.9))
	end
	local header = new("Frame", { Name = "Header", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 56), ZIndex = 22, Parent = frame }, {
		UIKit.padding(0, T.Space.XL),
	})
	UIKit.text({ Name = "Title", Text = opts.title or "", Weight = Enum.FontWeight.Heavy, TextSize = T.Text_.Title, Size = UDim2.new(1, -48, 1, 0), ZIndex = 22, Parent = header })
	local close = UIKit.button({ name = "Close", text = "✕", style = "ghost", size = UDim2.fromOffset(40, 40), parent = header, anchor = Vector2.new(1, 0.5), position = UDim2.new(1, 8, 0.5, 0) })
	close.ZIndex = 23
	new("Frame", { Name = "Rule", BackgroundColor3 = T.Line, BorderSizePixel = 0, Size = UDim2.new(1, 0, 0, 1), Position = UDim2.fromOffset(0, 56), ZIndex = 22, Parent = frame })
	local body = new("Frame", { Name = "Body", BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 57), Size = UDim2.new(1, 0, 1, -57), ZIndex = 22, Parent = frame }, {
		UIKit.padding(T.Space.L, T.Space.XL),
	}) :: Frame
	local closed = Instance.new("BindableEvent")
	local win = { Frame = frame, Body = body, Backdrop = backdrop, Header = header, IsOpen = false, Closed = closed.Event }
	local actionName = "AstraUIClose_" .. frame.Name .. tostring(math.random(1, 1e6))
	function win.Open()
		if win.IsOpen then
			return
		end
		win.IsOpen = true
		fit()
		backdrop.Visible = true
		frame.Position = UDim2.fromScale(0.5, 0.56)
		UIKit.tween(backdrop, { BackgroundTransparency = 0.45 }, T.Motion.Base)
		UIKit.tween(frame, { GroupTransparency = 0, Position = UDim2.fromScale(0.5, 0.5) }, T.Motion.Slow)
		ContextActionService:BindActionAtPriority(actionName, function(_, state)
			if state == Enum.UserInputState.Begin then
				win.Close()
			end
			return Enum.ContextActionResult.Sink
		end, false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.Escape, Enum.KeyCode.ButtonB)
		if UIKit.inputMode() == "Gamepad" then
			task.defer(function()
				for _, d in ipairs(body:GetDescendants()) do
					if d:IsA("GuiButton") and d.Selectable and d.Visible then
						GuiService.SelectedObject = d
						break
					end
				end
			end)
		end
		if opts.onOpen then
			opts.onOpen()
		end
	end
	function win.Close()
		if not win.IsOpen then
			return
		end
		win.IsOpen = false
		ContextActionService:UnbindAction(actionName)
		if GuiService.SelectedObject and GuiService.SelectedObject:IsDescendantOf(frame) then
			GuiService.SelectedObject = nil
		end
		UIKit.tween(backdrop, { BackgroundTransparency = 1 }, T.Motion.Base)
		local tw = UIKit.tween(frame, { GroupTransparency = 1, Position = UDim2.fromScale(0.5, 0.54) }, T.Motion.Base)
		if tw then
			tw.Completed:Wait()
		end
		if not win.IsOpen then
			backdrop.Visible = false
		end
		closed:Fire()
	end
	function win.Toggle()
		if win.IsOpen then
			win.Close()
		else
			win.Open()
		end
	end
	close.Activated:Connect(win.Close)
	backdrop.Activated:Connect(function()
		if opts.closeOnBackdrop ~= false then
			win.Close()
		end
	end)
	return win
end

-- ---------------------------------------------------------------- tabs (a row of pills; selected one filled)
function UIKit.tabs(parent: Instance, names: { string }, onSelect: (string) -> ())
	local row = new("Frame", { Name = "Tabs", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 40), Parent = parent }, {
		UIKit.list(Enum.FillDirection.Horizontal, T.Space.S),
	})
	local buttons = {}
	local current = names[1]
	local api: any = {}
	local function paint()
		for name, b in pairs(buttons) do
			local on = name == current
			b.BackgroundColor3 = on and T.Accent or T.Panel
			b.TextColor3 = on and Color3.new(1, 1, 1) or T.Dim
		end
	end
	for i, name in ipairs(names) do
		local b = UIKit.button({ name = name, text = name, style = "secondary", size = UDim2.new(0, 0, 1, 0), autoWidth = true, order = i, parent = row, radius = 999, textSize = 14 })
		buttons[name] = b
		b.Activated:Connect(function()
			api.Select(name)
		end)
	end
	function api.Select(name: string)
		current = name
		paint()
		onSelect(name)
	end
	function api.Current(): string
		return current
	end
	task.defer(paint)
	return api
end

-- ---------------------------------------------------------------- progress bar (animated fill, optional label)
function UIKit.progress(opts: { [string]: any })
	local color = opts.color or T.Accent
	local frame = new("Frame", {
		Name = opts.name or "Progress",
		BackgroundColor3 = T.Panel,
		Size = opts.size or UDim2.new(1, 0, 0, 14),
		Position = opts.position,
		LayoutOrder = opts.order or 0,
		Parent = opts.parent,
	}, { UIKit.corner(999), UIKit.stroke(T.Line, 1, 0.3) }) :: Frame
	local fill = new("Frame", { Name = "Fill", BackgroundColor3 = color, Size = UDim2.fromScale(0, 1), Parent = frame }, {
		UIKit.corner(999),
		UIKit.gradient(color:Lerp(Color3.new(1, 1, 1), 0.25), color, 0),
	}) :: Frame
	local label = opts.showText and UIKit.text({ Name = "Value", Text = "", TextSize = 12, Weight = Enum.FontWeight.Bold, TextXAlignment = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1), ZIndex = 3, Parent = frame }) or nil
	local api = { Frame = frame }
	function api.Set(value: number, max: number, instant: boolean?)
		local k = max > 0 and math.clamp(value / max, 0, 1) or 0
		if instant then
			fill.Size = UDim2.fromScale(k, 1)
		else
			UIKit.tween(fill, { Size = UDim2.fromScale(k, 1) }, T.Motion.Slow)
		end
		if label then
			label.Text = string.format("%s / %s", UIKit.formatNumber(math.floor(value)), UIKit.formatNumber(math.floor(max)))
		end
	end
	return api
end

-- ---------------------------------------------------------------- toasts (stacked at the top, slide in and out)
local toastHosts: { [ScreenGui]: Frame } = {}
function UIKit.toast(screen: ScreenGui, message: string, kind: string?, seconds: number?)
	local host = toastHosts[screen]
	if not host or not host.Parent then
		host = new("Frame", { Name = "Toasts", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 12), Size = UDim2.fromOffset(420, 400), ZIndex = 50, Parent = screen }, {
			UIKit.list(Enum.FillDirection.Vertical, T.Space.S, Enum.HorizontalAlignment.Center),
		}) :: Frame
		toastHosts[screen] = host
	end
	local color = kind == "good" and T.Good or kind == "bad" and T.Bad or kind == "warn" and T.Warn or T.Accent2
	local card = new("CanvasGroup", { Name = "Toast", BackgroundColor3 = T.Bg, Size = UDim2.fromOffset(0, 48), AutomaticSize = Enum.AutomaticSize.X, GroupTransparency = 1, ZIndex = 50, Parent = host }, {
		UIKit.corner(T.Radius.L),
		UIKit.stroke(color, 1.5, 0.2),
		UIKit.padding(0, T.Space.L),
		new("UISizeConstraint", { MaxSize = Vector2.new(420, 48) }),
	}) :: CanvasGroup
	local row = new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, ZIndex = 51, Parent = card }, {
		UIKit.list(Enum.FillDirection.Horizontal, T.Space.S, Enum.HorizontalAlignment.Left, Enum.VerticalAlignment.Center),
	})
	new("Frame", { BackgroundColor3 = color, Size = UDim2.fromOffset(8, 8), LayoutOrder = 1, ZIndex = 51, Parent = row }, { UIKit.corner(999) })
	UIKit.text({ Text = message, TextSize = 15, Weight = Enum.FontWeight.SemiBold, TextWrapped = false, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.new(0, 0, 1, 0), LayoutOrder = 2, ZIndex = 51, Parent = row })
	UIKit.tween(card, { GroupTransparency = 0 }, T.Motion.Base)
	task.delay(seconds or 3, function()
		local tw = UIKit.tween(card, { GroupTransparency = 1 }, T.Motion.Base)
		if tw then
			tw.Completed:Wait()
		end
		card:Destroy()
	end)
end

-- ---------------------------------------------------------------- tooltips (mouse hover, gamepad selection, touch hold)
local tipLabel: Frame? = nil
function UIKit.tooltip(screen: ScreenGui, target: GuiObject, getText: () -> string)
	local function ensure(): Frame
		if tipLabel and tipLabel.Parent == screen then
			return tipLabel
		end
		local f = new("Frame", { Name = "Tooltip", BackgroundColor3 = T.Bg, AutomaticSize = Enum.AutomaticSize.XY, Visible = false, ZIndex = 60, Parent = screen }, {
			UIKit.corner(T.Radius.S),
			UIKit.stroke(T.Line, 1, 0),
			UIKit.padding(T.Space.S, T.Space.M),
			new("UISizeConstraint", { MaxSize = Vector2.new(260, 400) }),
		}) :: Frame
		UIKit.text({ Name = "Text", Text = "", TextSize = 14, AutomaticSize = Enum.AutomaticSize.XY, Size = UDim2.new(0, 0, 0, 0), RichText = true, ZIndex = 61, Parent = f })
		tipLabel = f
		return f
	end
	local function show()
		local f = ensure()
		local label = f:FindFirstChild("Text") :: TextLabel
		label.Text = getText()
		local scale = screen:FindFirstChild("Scale") :: UIScale?
		local s = scale and scale.Scale or 1
		local p = target.AbsolutePosition + Vector2.new(target.AbsoluteSize.X + 8, 0)
		f.Position = UDim2.fromOffset(p.X / s, p.Y / s)
		f.Visible = true
	end
	local function hide()
		if tipLabel then
			tipLabel.Visible = false
		end
	end
	target.MouseEnter:Connect(show)
	target.MouseLeave:Connect(hide)
	target.SelectionGained:Connect(show)
	target.SelectionLost:Connect(hide)
	target.AncestryChanged:Connect(function(_, parent)
		if not parent then
			hide()
		end
	end)
	local holding = false
	target.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch then
			holding = true
			task.delay(0.45, function()
				if holding then
					show()
				end
			end)
		end
	end)
	target.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch then
			holding = false
			task.delay(1.2, hide)
		end
	end)
end

-- ---------------------------------------------------------------- confirm dialog (yields, returns true or false)
function UIKit.confirm(screen: ScreenGui, opts: { [string]: any }): boolean
	local win = UIKit.window(screen, { name = "Confirm", title = opts.title or "Are you sure?", size = Vector2.new(420, 220), closeOnBackdrop = true })
	win.Backdrop.ZIndex = 40
	UIKit.text({ Text = opts.text or "", TextColor3 = T.Dim, Size = UDim2.new(1, 0, 0, 60), Parent = win.Body })
	local row = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, T.TouchTarget), Parent = win.Body }, {
		UIKit.list(Enum.FillDirection.Horizontal, T.Space.S, Enum.HorizontalAlignment.Right),
	})
	local result = false
	local done = Instance.new("BindableEvent")
	UIKit.button({ text = opts.cancelText or "Cancel", style = "secondary", order = 1, parent = row, onClick = function()
		win.Close()
	end })
	UIKit.button({ text = opts.confirmText or "Confirm", style = opts.danger and "danger" or "primary", order = 2, parent = row, onClick = function()
		result = true
		win.Close()
	end })
	win.Closed:Connect(function()
		done:Fire()
	end)
	win.Open()
	done.Event:Wait()
	win.Backdrop:Destroy()
	return result
end

-- ---------------------------------------------------------------- search box (debounced)
function UIKit.search(opts: { [string]: any }): TextBox
	local box = new("TextBox", {
		Name = "Search",
		PlaceholderText = opts.placeholder or "Search",
		PlaceholderColor3 = T.Dim,
		Text = "",
		ClearTextOnFocus = false,
		FontFace = UIKit.font(Enum.FontWeight.Medium),
		TextSize = 15,
		TextColor3 = T.Text,
		TextXAlignment = Enum.TextXAlignment.Left,
		BackgroundColor3 = T.Panel,
		Size = opts.size or UDim2.new(0, 240, 0, 40),
		LayoutOrder = opts.order or 0,
		Parent = opts.parent,
	}, { UIKit.corner(T.Radius.M), UIKit.stroke(T.Line, 1, 0), UIKit.padding(0, T.Space.M) }) :: TextBox
	local stamp = 0
	box:GetPropertyChangedSignal("Text"):Connect(function()
		stamp += 1
		local mine = stamp
		task.delay(0.15, function()
			if mine == stamp and opts.onChanged then
				opts.onChanged(box.Text)
			end
		end)
	end)
	return box
end

-- ---------------------------------------------------------------- slider (drag, click, gamepad left/right)
function UIKit.slider(opts: { [string]: any })
	local minV, maxV, step = opts.min or 0, opts.max or 1, opts.step or 0.05
	local value = opts.value or minV
	local frame = new("Frame", { Name = opts.name or "Slider", BackgroundTransparency = 1, Size = opts.size or UDim2.new(1, 0, 0, 44), LayoutOrder = opts.order or 0, Parent = opts.parent })
	UIKit.text({ Text = opts.label or "", TextSize = 15, Size = UDim2.new(0.4, 0, 1, 0), Parent = frame })
	local valueText = UIKit.text({ Text = "", TextSize = 14, TextColor3 = T.Dim, TextXAlignment = Enum.TextXAlignment.Right, AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 56, 1, 0), Parent = frame })
	local track = new("TextButton", { Name = "Track", Text = "", AutoButtonColor = false, BackgroundColor3 = T.Panel, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0.4, 0, 0.5, 0), Size = UDim2.new(0.6, -68, 0, 8), Selectable = true, SelectionImageObject = UIKit.selectionRing(), Parent = frame }, {
		UIKit.corner(999),
	}) :: TextButton
	local fill = new("Frame", { BackgroundColor3 = T.Accent, Size = UDim2.fromScale(0, 1), Parent = track }, { UIKit.corner(999) }) :: Frame
	local knob = new("Frame", { BackgroundColor3 = Color3.new(1, 1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(20, 20), Position = UDim2.fromScale(0, 0.5), ZIndex = 3, Parent = track }, { UIKit.corner(999), UIKit.stroke(T.Accent, 2, 0) }) :: Frame
	local api = { Frame = frame }
	local function render()
		local k = (value - minV) / math.max(1e-6, maxV - minV)
		fill.Size = UDim2.fromScale(k, 1)
		knob.Position = UDim2.fromScale(k, 0.5)
		valueText.Text = opts.format and opts.format(value) or string.format("%d%%", math.floor(k * 100 + 0.5))
	end
	function api.Set(v: number, fire: boolean?)
		local snapped = math.clamp(math.floor((v - minV) / step + 0.5) * step + minV, minV, maxV)
		if snapped ~= value then
			value = snapped
			render()
			if fire ~= false and opts.onChanged then
				opts.onChanged(value)
			end
		end
	end
	function api.Get(): number
		return value
	end
	local dragging = false
	local function fromX(x: number)
		local k = math.clamp((x - track.AbsolutePosition.X) / math.max(1, track.AbsoluteSize.X), 0, 1)
		api.Set(minV + k * (maxV - minV))
	end
	track.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = true
			fromX(input.Position.X)
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if dragging and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
			fromX(input.Position.X)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = false
		end
	end)
	UserInputService.InputBegan:Connect(function(input)
		if GuiService.SelectedObject == track then
			if input.KeyCode == Enum.KeyCode.DPadRight or input.KeyCode == Enum.KeyCode.Right then
				api.Set(value + step)
			elseif input.KeyCode == Enum.KeyCode.DPadLeft or input.KeyCode == Enum.KeyCode.Left then
				api.Set(value - step)
			end
		end
	end)
	render()
	return api
end

-- ---------------------------------------------------------------- toggle switch
function UIKit.toggle(opts: { [string]: any })
	local on = opts.value == true
	local row = new("Frame", { Name = opts.name or "Toggle", BackgroundTransparency = 1, Size = opts.size or UDim2.new(1, 0, 0, 44), LayoutOrder = opts.order or 0, Parent = opts.parent })
	UIKit.text({ Text = opts.label or "", TextSize = 15, Size = UDim2.new(1, -70, 1, 0), Parent = row })
	local sw = new("TextButton", { Name = "Switch", Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, 0, 0.5, 0), Size = UDim2.fromOffset(52, 30), BackgroundColor3 = T.Panel, Selectable = true, SelectionImageObject = UIKit.selectionRing(), Parent = row }, {
		UIKit.corner(999),
		UIKit.stroke(T.Line, 1, 0),
	}) :: TextButton
	local dot = new("Frame", { BackgroundColor3 = Color3.new(1, 1, 1), AnchorPoint = Vector2.new(0, 0.5), Size = UDim2.fromOffset(22, 22), Position = UDim2.new(0, 4, 0.5, 0), Parent = sw }, { UIKit.corner(999) }) :: Frame
	local api = { Frame = row }
	local function render(animate: boolean)
		local goalBg = on and T.Accent or T.Panel
		local goalPos = on and UDim2.new(1, -26, 0.5, 0) or UDim2.new(0, 4, 0.5, 0)
		if animate then
			UIKit.tween(sw, { BackgroundColor3 = goalBg }, T.Motion.Fast)
			UIKit.tween(dot, { Position = goalPos }, T.Motion.Base)
		else
			sw.BackgroundColor3 = goalBg
			dot.Position = goalPos
		end
	end
	function api.Set(v: boolean, fire: boolean?)
		on = v
		render(true)
		if fire ~= false and opts.onChanged then
			opts.onChanged(on)
		end
	end
	function api.Get(): boolean
		return on
	end
	sw.Activated:Connect(function()
		api.Set(not on)
	end)
	render(false)
	return api
end

-- ---------------------------------------------------------------- coin amount (icon dot + number)
function UIKit.coins(parent: Instance, amount: number, size: number?): TextLabel
	local row = new("Frame", { Name = "Coins", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.new(0, 0, 0, size or 20), Parent = parent }, {
		UIKit.list(Enum.FillDirection.Horizontal, 6, Enum.HorizontalAlignment.Left, Enum.VerticalAlignment.Center),
	})
	new("Frame", { Name = "Coin", BackgroundColor3 = T.Coin, Size = UDim2.fromOffset((size or 20) - 4, (size or 20) - 4), LayoutOrder = 1, Parent = row }, {
		UIKit.corner(999),
		UIKit.stroke(Color3.fromRGB(196, 140, 20), 1.5, 0),
	})
	return UIKit.text({ Name = "Amount", Text = UIKit.formatNumber(amount), TextSize = (size or 20) - 2, Weight = Enum.FontWeight.Bold, AutomaticSize = Enum.AutomaticSize.X, TextWrapped = false, Size = UDim2.new(0, 0, 1, 0), LayoutOrder = 2, Parent = row })
end

-- Count a number up or down smoothly in a label (coins, XP).
function UIKit.countTo(label: TextLabel, from: number, to: number, duration: number?)
	if UIKit.ReduceMotion or from == to then
		label.Text = UIKit.formatNumber(to)
		return
	end
	local d = duration or 0.5
	local t0 = os.clock()
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local k = math.clamp((os.clock() - t0) / d, 0, 1)
		local e = 1 - (1 - k) ^ 3
		label.Text = UIKit.formatNumber(from + (to - from) * e)
		if k >= 1 then
			conn:Disconnect()
		end
	end)
end

-- Screens talk through one bus: the HUD's Shop button calls UIKit.open("Shop"); the shop listens with UIKit.onOpen.
-- (Every LocalScript that requires this module gets the same table, so they share the bus.)
local bus = Instance.new("BindableEvent")
function UIKit.open(screenName: string)
	bus:Fire(screenName)
end
function UIKit.onOpen(screenName: string, fn: () -> ()): RBXScriptConnection
	return bus.Event:Connect(function(name)
		if name == screenName then
			fn()
		end
	end)
end

-- Keyboard and gamepad shortcut that works only while no TextBox has focus.
function UIKit.bindKeys(name: string, keys: { Enum.KeyCode }, fn: () -> ())
	ContextActionService:BindAction(name, function(_, state)
		if state == Enum.UserInputState.Begin and not UserInputService:GetFocusedTextBox() then
			fn()
		end
		return Enum.ContextActionResult.Pass
	end, false, table.unpack(keys))
end

return UIKit
