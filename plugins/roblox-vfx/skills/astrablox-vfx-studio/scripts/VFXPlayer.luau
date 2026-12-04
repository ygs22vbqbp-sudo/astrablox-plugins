--!strict
-- Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
-- VFXPlayer: plays an AstraBlox VFX model (made by vfx_build.py) from its Timeline module.
--
--   local VFXPlayer = require(path.to.VFXPlayer)
--   local handle = VFXPlayer.play(ReplicatedStorage.VFX.Fireball, CFrame.new(0, 5, 0))       -- at a position
--   VFXPlayer.play(ReplicatedStorage.VFX.HealAura, character.HumanoidRootPart)                -- follows a part
--   handle:Stop()                                                                               -- stop a looping one
--
-- Play effects on clients (a RemoteEvent from the server with the effect name and CFrame): that keeps the server
-- free and every player sees smooth particles. The model needs a Part named "Root" and a ModuleScript "Timeline".

local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local Workspace = game:GetService("Workspace")

export type Handle = { Model: Model, Stop: (self: Handle) -> (), Done: boolean }
export type Options = { parent: Instance?, loop: boolean?, scale: number? }

local VFXPlayer = {}

local function tween(inst: Instance, dur: number, style: string, dir: string, goal: { [string]: any })
	local info = TweenInfo.new(math.max(dur, 0), (Enum.EasingStyle :: any)[style] or Enum.EasingStyle.Quad, (Enum.EasingDirection :: any)[dir] or Enum.EasingDirection.Out)
	TweenService:Create(inst, info, goal):Play()
end

local function shake(magnitude: number, duration: number)
	local camera = Workspace.CurrentCamera
	if not camera then return end
	local t0 = os.clock()
	local conn: RBXScriptConnection
	conn = game:GetService("RunService").RenderStepped:Connect(function()
		local k = 1 - (os.clock() - t0) / duration
		if k <= 0 then
			conn:Disconnect()
			return
		end
		local m = magnitude * k * k
		camera.CFrame *= CFrame.Angles(math.rad((math.random() - 0.5) * m), math.rad((math.random() - 0.5) * m), 0)
	end)
end

local function find(model: Model, path: string): Instance?
	local node: Instance? = model
	for part in string.gmatch(path, "[^%.]+") do
		node = node and node:FindFirstChild(part)
	end
	return node
end

local function schedule(model: Model, timeline: any, alive: () -> boolean)
	for _, ev in ipairs(timeline.events) do
		task.delay(ev.t, function()
			if not alive() then return end
			local target = ev.path and find(model, ev.path)
			if ev.kind == "emit" and target and target:IsA("ParticleEmitter") then
				target:Emit(ev.count)
			elseif ev.kind == "enable" and target then
				(target :: any).Enabled = ev.value
			elseif ev.kind == "set" and target then
				for k, v in pairs(ev.props) do (target :: any)[k] = v end
			elseif ev.kind == "tween" and target then
				tween(target, ev.dur, ev.style, ev.dir, ev.props)
			elseif ev.kind == "shake" and game:GetService("RunService"):IsClient() then
				shake(ev.magnitude, ev.dur)
			elseif ev.kind == "sound" then
				local s = Instance.new("Sound")
				s.SoundId = ev.id
				s.Volume = ev.volume or 0.7
				s.PlaybackSpeed = ev.speed or 1
				s.Parent = model:FindFirstChild("Root") or model
				s:Play()
				Debris:AddItem(s, 10)
			end
		end)
	end
end

function VFXPlayer.play(template: Model, where: CFrame | BasePart | Attachment, opts: Options?): Handle
	local options: Options = opts or ({} :: Options)
	local model = template:Clone()
	local timeline = require(model:FindFirstChild("Timeline") :: ModuleScript) :: any
	local root = model:FindFirstChild("Root") :: BasePart
	if typeof(where) == "CFrame" then
		model:PivotTo(where)
	elseif typeof(where) == "Instance" and where:IsA("BasePart") then
		model:PivotTo(where.CFrame)
		for _, p in ipairs(model:GetDescendants()) do
			if p:IsA("BasePart") then p.Anchored = false end
		end
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1, weld.Parent = where, root, root
		for _, p in ipairs(model:GetDescendants()) do
			if p:IsA("BasePart") and p ~= root then
				local w = Instance.new("WeldConstraint"); w.Part0, w.Part1, w.Parent = root, p, p
			end
		end
	elseif typeof(where) == "Instance" and where:IsA("Attachment") then
		model:PivotTo(where.WorldCFrame)
	end
	if options.scale and options.scale ~= 1 then
		model:ScaleTo(options.scale)
	end
	model.Parent = options.parent or Workspace
	local stopped = false
	local handle = { Model = model, Done = false } :: any
	function handle.Stop(self: Handle)
		if stopped then return end
		stopped = true
		for _, d in ipairs(model:GetDescendants()) do
			if d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") then (d :: any).Enabled = false end
		end
		Debris:AddItem(model, timeline.linger or 2)
		handle.Done = true
	end
	local loop = if options.loop ~= nil then options.loop else timeline.loop
	task.spawn(function()
		repeat
			schedule(model, timeline, function() return not stopped end)
			task.wait(timeline.duration)
		until stopped or not loop
		if not stopped then handle:Stop() end
	end)
	return handle :: Handle
end

return VFXPlayer
