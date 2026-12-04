--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Shop server (Script, ServerScriptService.AstraUI.Shop)

	Purchases are decided here, never on the client: the item must exist in the Catalog, the price comes from the
	Catalog, the player must afford it and must not already own a permanent item. Each player can try at most
	4 purchases a second. Returns { ok, message, coins }.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local AstraUI = ReplicatedStorage:WaitForChild("AstraUI")
local Net = require(AstraUI:WaitForChild("Net"))
local Catalog = require(AstraUI:WaitForChild("Catalog"))
local PlayerData = require(ServerScriptService:WaitForChild("AstraUI"):WaitForChild("PlayerData"))

local purchase = Net.func("AstraUI_Purchase")
local notify = Net.event("AstraUI_Notify")

purchase.OnServerInvoke = function(player: Player, itemId: any)
	if not Net.allow(player, "purchase", 4, 1) then
		return { ok = false, message = "Slow down a little." }
	end
	if not Net.check.id(itemId) then
		return { ok = false, message = "That item doesn't exist." }
	end
	local item = Catalog.get(itemId)
	if not item then
		return { ok = false, message = "That item doesn't exist." }
	end
	local d = PlayerData.get(player)
	if not d then
		return { ok = false, message = "Your data is still loading. Try again in a moment." }
	end
	if item.kind == "permanent" and d.Owned[item.id] then
		return { ok = false, message = "You already own " .. item.name .. ".", coins = d.Coins }
	end
	if d.Coins < item.price then
		return { ok = false, message = "You need " .. (item.price - d.Coins) .. " more coins.", coins = d.Coins }
	end
	PlayerData.update(player, function(data)
		data.Coins -= item.price
		if item.kind == "permanent" then
			data.Owned[item.id] = true
		else
			data.Counts[item.id] = (data.Counts[item.id] or 0) + 1
		end
	end)
	notify:FireClient(player, "Bought " .. item.name .. "!", "good")
	return { ok = true, message = "Bought " .. item.name .. "!", coins = PlayerData.get(player).Coins }
end
