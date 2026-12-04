--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Inventory server (Script, ServerScriptService.AstraUI.Inventory)

	Equip and hotbar changes are checked here: the player must own the item, the slot must exist, and each player can
	make at most 8 changes a second. The client only asks.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local AstraUI = ReplicatedStorage:WaitForChild("AstraUI")
local Net = require(AstraUI:WaitForChild("Net"))
local Catalog = require(AstraUI:WaitForChild("Catalog"))
local PlayerData = require(ServerScriptService:WaitForChild("AstraUI"):WaitForChild("PlayerData"))

local equip = Net.func("AstraUI_Equip")
local setHotbar = Net.func("AstraUI_SetHotbar")
local SLOT_FOR = { Weapons = "Weapon", Pets = "Pet" }
local HOTBAR_SLOTS = 3

local function owns(d, id: string): boolean
	return d.Owned[id] == true or (d.Counts[id] or 0) > 0
end

equip.OnServerInvoke = function(player: Player, itemId: any)
	if not Net.allow(player, "equip", 8, 1) or not Net.check.id(itemId) then
		return { ok = false, message = "Try again." }
	end
	local item = Catalog.get(itemId)
	local d = PlayerData.get(player)
	if not item or not d or not owns(d, item.id) then
		return { ok = false, message = "You don't own that." }
	end
	local slot = SLOT_FOR[item.category]
	if not slot then
		return { ok = false, message = item.name .. " can't be equipped. Put it on your hotbar." }
	end
	local unequip = d.Equipped[slot] == item.id
	PlayerData.update(player, function(data)
		data.Equipped[slot] = if unequip then nil else item.id
	end)
	return { ok = true, equipped = not unequip }
end

setHotbar.OnServerInvoke = function(player: Player, slot: any, itemId: any)
	if not Net.allow(player, "hotbar", 8, 1) or not Net.check.integer(slot, 1, HOTBAR_SLOTS) then
		return { ok = false }
	end
	local d = PlayerData.get(player)
	if not d then
		return { ok = false }
	end
	if itemId ~= "" and (not Net.check.id(itemId) or not Catalog.get(itemId) or not owns(d, itemId)) then
		return { ok = false, message = "You don't own that." }
	end
	PlayerData.update(player, function(data)
		for i = 1, HOTBAR_SLOTS do
			if data.Hotbar[i] == itemId then
				data.Hotbar[i] = "" -- one item, one slot
			end
		end
		data.Hotbar[slot] = itemId
	end)
	return { ok = true }
end
