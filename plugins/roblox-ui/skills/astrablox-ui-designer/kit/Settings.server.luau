--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Settings server (Script, ServerScriptService.AstraUI.Settings)

	Saves a player's settings after checking each value's type and range, so the saved record can't be filled with junk.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local AstraUI = ReplicatedStorage:WaitForChild("AstraUI")
local Net = require(AstraUI:WaitForChild("Net"))
local PlayerData = require(ServerScriptService:WaitForChild("AstraUI"):WaitForChild("PlayerData"))

local RULES = {
	Music = function(v) return Net.check.number(v, 0, 1) end,
	Sfx = function(v) return Net.check.number(v, 0, 1) end,
	UiScale = function(v) return Net.check.number(v, 0.7, 1.3) end,
	ReduceMotion = Net.check.boolean,
	ShowTips = Net.check.boolean,
}

local save = Net.func("AstraUI_SaveSettings")
save.OnServerInvoke = function(player: Player, settings: any)
	if not Net.allow(player, "settings", 3, 2) or type(settings) ~= "table" then
		return { ok = false }
	end
	local clean = {}
	for k, check in pairs(RULES) do
		if settings[k] ~= nil then
			if not check(settings[k]) then
				return { ok = false, message = "That setting isn't valid: " .. k }
			end
			clean[k] = settings[k]
		end
	end
	PlayerData.update(player, function(d)
		for k, v in pairs(clean) do
			d.Settings[k] = v
		end
	end)
	return { ok = true }
end
