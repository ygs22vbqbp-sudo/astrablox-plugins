--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI PlayerData (ModuleScript, ServerScriptService.AstraUI.PlayerData)

	One saved record per player: coins, owned items, item counts, equipped items, hotbar and settings. Loaded when the
	player joins (with retries), cached for the session, saved on leave, every two minutes and on shutdown. Coins are
	mirrored to leaderstats so other scripts and the leaderboard see them. In Studio without "Enable Studio Access to
	API Services" it runs on defaults and says so once.

	local PlayerData = require(ServerScriptService.AstraUI.PlayerData)
	PlayerData.update(player, function(d) d.Coins += 50 end)   -- every change goes through update, which tells the client
]]
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage:WaitForChild("AstraUI"):WaitForChild("Net"))

local PlayerData = {}
local STORE_NAME = "AstraUI_PlayerData_v1"
local store = nil
local okStore, errStore = pcall(function()
	store = DataStoreService:GetDataStore(STORE_NAME)
end)
if not okStore then
	warn("[AstraUI] Data won't save in this session:", errStore)
end

local DEFAULT = {
	Coins = 500,
	Owned = { starter_sword = true },
	Counts = {},
	Equipped = { Weapon = "starter_sword" },
	Hotbar = { "starter_sword", "", "" },
	Settings = { Music = 0.5, Sfx = 0.8, UiScale = 1, ReduceMotion = false, ShowTips = true },
	Level = 1,
	XP = 0,
}

local function deepCopy(t)
	local out = {}
	for k, v in pairs(t) do
		out[k] = type(v) == "table" and deepCopy(v) or v
	end
	return out
end
local function reconcile(data, default)
	for k, v in pairs(default) do
		if data[k] == nil then
			data[k] = type(v) == "table" and deepCopy(v) or v
		elseif type(v) == "table" and type(data[k]) == "table" then
			reconcile(data[k], v)
		end
	end
	return data
end

local cache: { [Player]: any } = {}
local dirty: { [Player]: boolean } = {}
local changed = Net.event("AstraUI_DataChanged")
local warnedStudio = false

local function key(p: Player): string
	return "u_" .. p.UserId
end

local function load(p: Player)
	if not store then
		return deepCopy(DEFAULT)
	end
	for attempt = 1, 3 do
		local ok, result = pcall(function()
			return store:GetAsync(key(p))
		end)
		if ok then
			return reconcile(type(result) == "table" and result or {}, DEFAULT)
		end
		if RunService:IsStudio() and not warnedStudio then
			warnedStudio = true
			warn("[AstraUI] DataStore unavailable in Studio (turn on API access in Game Settings > Security). Using defaults.")
			return deepCopy(DEFAULT)
		end
		task.wait(attempt * 2)
	end
	warn("[AstraUI] Couldn't load data for", p.Name, "- using defaults and not saving over the real data.")
	local d = deepCopy(DEFAULT)
	d.__noSave = true
	return d
end

local function save(p: Player)
	local d = cache[p]
	if not d or d.__noSave or not store or not dirty[p] then
		return
	end
	local copy = deepCopy(d)
	for attempt = 1, 3 do
		local ok, err = pcall(function()
			store:UpdateAsync(key(p), function()
				return copy
			end)
		end)
		if ok then
			dirty[p] = nil
			return
		end
		warn("[AstraUI] Save failed for", p.Name, err)
		task.wait(attempt * 2)
	end
end

local function publicView(d)
	return { Coins = d.Coins, Owned = d.Owned, Counts = d.Counts, Equipped = d.Equipped, Hotbar = d.Hotbar, Settings = d.Settings, Level = d.Level, XP = d.XP }
end

local function setupLeaderstats(p: Player, d)
	local ls = p:FindFirstChild("leaderstats") or Instance.new("Folder")
	ls.Name = "leaderstats"
	ls.Parent = p
	local coins = ls:FindFirstChild("Coins") or Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Value = d.Coins
	coins.Parent = ls
	p:SetAttribute("Level", d.Level)
	p:SetAttribute("XP", d.XP)
	p:SetAttribute("XPToNext", 100 + (d.Level - 1) * 50)
end

function PlayerData.get(p: Player)
	while p.Parent and not cache[p] do
		task.wait()
	end
	return cache[p]
end

-- The only way to change data: the callback edits the record, then leaderstats and the client are updated.
function PlayerData.update(p: Player, fn: (any) -> ())
	local d = PlayerData.get(p)
	if not d then
		return nil
	end
	fn(d)
	d.Coins = math.max(0, math.floor(d.Coins))
	dirty[p] = true
	local ls = p:FindFirstChild("leaderstats")
	local coins = ls and ls:FindFirstChild("Coins")
	if coins then
		(coins :: IntValue).Value = d.Coins
	end
	p:SetAttribute("Level", d.Level)
	p:SetAttribute("XP", d.XP)
	p:SetAttribute("XPToNext", 100 + (d.Level - 1) * 50)
	changed:FireClient(p, publicView(d))
	return d
end

function PlayerData.addXP(p: Player, amount: number)
	PlayerData.update(p, function(d)
		d.XP += amount
		while d.XP >= 100 + (d.Level - 1) * 50 do
			d.XP -= 100 + (d.Level - 1) * 50
			d.Level += 1
		end
	end)
end

local getData = Net.func("AstraUI_GetData")
getData.OnServerInvoke = function(p: Player)
	local d = PlayerData.get(p)
	return d and publicView(d) or nil
end

Players.PlayerAdded:Connect(function(p)
	local d = load(p)
	if not p.Parent then
		return
	end
	cache[p] = d
	setupLeaderstats(p, d)
	changed:FireClient(p, publicView(d))
end)
for _, p in ipairs(Players:GetPlayers()) do
	task.spawn(function()
		local d = load(p)
		cache[p] = d
		setupLeaderstats(p, d)
	end)
end
Players.PlayerRemoving:Connect(function(p)
	save(p)
	cache[p] = nil
	dirty[p] = nil
end)
game:BindToClose(function()
	local threads = {}
	for p in pairs(cache) do
		table.insert(threads, task.spawn(save, p))
	end
	task.wait(2)
end)
task.spawn(function()
	while true do
		task.wait(120)
		for p in pairs(cache) do
			task.spawn(save, p)
		end
	end
end)

return PlayerData
