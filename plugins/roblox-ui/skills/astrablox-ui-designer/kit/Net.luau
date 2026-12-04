--!nonstrict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
--[[
	AstraUI Net (ModuleScript, ReplicatedStorage.AstraUI.Net)

	Remotes live in ReplicatedStorage.AstraUIRemotes. The server makes them; clients wait for them. Server helpers
	check every argument a client sends (type, length, range) and rate-limit each player, because a client can send
	anything. Never trust the client with prices, currency or ownership: the server looks those up itself.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Net = {}
local IS_SERVER = RunService:IsServer()

local function folder(): Folder
	local f = ReplicatedStorage:FindFirstChild("AstraUIRemotes")
	if f then
		return f :: Folder
	end
	if IS_SERVER then
		local nf = Instance.new("Folder")
		nf.Name = "AstraUIRemotes"
		nf.Parent = ReplicatedStorage
		return nf
	end
	return ReplicatedStorage:WaitForChild("AstraUIRemotes") :: Folder
end

local function get(className: string, name: string): Instance
	local f = folder()
	local r = f:FindFirstChild(name)
	if r then
		return r
	end
	if IS_SERVER then
		local nr = Instance.new(className)
		nr.Name = name
		nr.Parent = f
		return nr
	end
	return f:WaitForChild(name)
end

function Net.event(name: string): RemoteEvent
	return get("RemoteEvent", name) :: RemoteEvent
end

function Net.func(name: string): RemoteFunction
	return get("RemoteFunction", name) :: RemoteFunction
end

-- ---------------------------------------------------------------- server-side checks
-- Allow `count` calls per `seconds` for each player and key (a token bucket).
local buckets: { [string]: { t: number, n: number } } = {}
function Net.allow(player: Player, key: string, count: number, seconds: number): boolean
	local id = tostring(player.UserId) .. ":" .. key
	local now = os.clock()
	local b = buckets[id]
	if not b then
		b = { t = now, n = count }
		buckets[id] = b
	end
	b.n = math.min(count, b.n + (now - b.t) * (count / seconds))
	b.t = now
	if b.n < 1 then
		return false
	end
	b.n -= 1
	return true
end
if IS_SERVER then
	game:GetService("Players").PlayerRemoving:Connect(function(p)
		local prefix = tostring(p.UserId) .. ":"
		for id in pairs(buckets) do
			if id:sub(1, #prefix) == prefix then
				buckets[id] = nil
			end
		end
	end)
end

Net.check = {}
function Net.check.id(v: any, maxLen: number?): boolean
	return type(v) == "string" and #v > 0 and #v <= (maxLen or 64) and v:match("^[%w_%-]+$") ~= nil
end
function Net.check.number(v: any, minV: number, maxV: number): boolean
	return type(v) == "number" and v == v and v >= minV and v <= maxV
end
function Net.check.integer(v: any, minV: number, maxV: number): boolean
	return Net.check.number(v, minV, maxV) and math.floor(v) == v
end
function Net.check.boolean(v: any): boolean
	return type(v) == "boolean"
end

return Net
