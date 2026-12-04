--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Catalog (ModuleScript, ReplicatedStorage.AstraUI.Catalog)

	Every item the shop sells and the inventory shows. Clients read it to draw cards; the server reads the same table
	to check prices, so a client can never set its own price. Replace the icons with your own image ids (rbxassetid://).
	kind "permanent" = bought once and kept; "consumable" = can be bought again (adds to a count).
]]
local Catalog = {}

Catalog.Categories = { "Featured", "Weapons", "Pets", "Boosts" }

Catalog.Items = {
	{ id = "starter_sword", name = "Starter Sword", category = "Weapons", price = 0, rarity = "Common", kind = "permanent", icon = "rbxassetid://0", description = "A trusty blade.", stats = { Damage = 10 } },
	{ id = "ember_blade", name = "Ember Blade", category = "Weapons", price = 750, rarity = "Rare", kind = "permanent", icon = "rbxassetid://0", description = "Leaves a trail of fire.", stats = { Damage = 22 } },
	{ id = "void_scythe", name = "Void Scythe", category = "Weapons", price = 4800, rarity = "Legendary", kind = "permanent", icon = "rbxassetid://0", description = "Cuts through shadows.", stats = { Damage = 48 }, featured = true },
	{ id = "pup", name = "Pocket Pup", category = "Pets", price = 300, rarity = "Common", kind = "permanent", icon = "rbxassetid://0", description = "Follows you everywhere.", stats = { Luck = 1 } },
	{ id = "drake", name = "Ember Drake", category = "Pets", price = 2600, rarity = "Epic", kind = "permanent", icon = "rbxassetid://0", description = "A tiny dragon friend.", stats = { Luck = 4 }, featured = true },
	{ id = "speed_boost", name = "Speed Boost", category = "Boosts", price = 120, rarity = "Uncommon", kind = "consumable", icon = "rbxassetid://0", description = "+8 speed for 5 minutes.", stats = { Duration = 300 } },
	{ id = "coin_boost", name = "2x Coins", category = "Boosts", price = 450, rarity = "Rare", kind = "consumable", icon = "rbxassetid://0", description = "Double coins for 10 minutes.", stats = { Duration = 600 }, featured = true },
}

local byId = {}
for i, item in ipairs(Catalog.Items) do
	item.order = i
	byId[item.id] = item
end

function Catalog.get(id: string)
	return byId[id]
end

return Catalog
