
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local FootballerUtil = require(ReplicatedStorage.Shared.FootballerUtil)
local FoodFX = require(ReplicatedStorage.Shared.FoodFX)
local AnimationLibrary = require(ReplicatedStorage.Shared.AnimationLibrary)
local AreaUtil = require(ReplicatedStorage.Shared.AreaUtil)
local FoodsConfig = require(ReplicatedStorage.Config.FoodsConfig)
local GameConfig = require(ReplicatedStorage.Config.GameConfig)
local Janitor = require(ReplicatedStorage.Shared.Janitor)
local ProjectileMath = require(ReplicatedStorage.Shared.ProjectileMath)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RigDresser = require(ReplicatedStorage.Shared.RigDresser)
local Signal = require(ReplicatedStorage.Shared.Signal)

local parent = script.Parent
local AreaBanner = require(parent.AreaBanner)
local CameraRig = require(parent.CameraRig)
local ClientState = require(parent.ClientState)
local DataController = require(parent.DataController)
local FogController = require(parent.FogController)
local HUDController = require(parent.HUDController)
local LuckMeter = require(parent.LuckMeter)
local Movement = require(parent.Movement)
local MusicController = require(parent.MusicController)
local RevealSequence = require(parent.RevealSequence)
local RingRushFlight = require(parent.RingRush.RingRushFlight)
local ScreenFX = require(parent.ScreenFX)
local Sounds = require(parent.Sounds)
local SuperThrow = require(parent.SuperThrow)
local ThrowMeter = require(parent.ThrowMeter)
local UIKit = require(parent.UIKit)

local ThrowController = {}

ThrowController.Finished = Signal.new()

local LocalPlayer = Players.LocalPlayer
local v = false
local starterArea = nil
local z = nil
local v2 = 0

local function setOtherPlayersVisible(p)
	for _, v3 in ipairs(Players:GetPlayers()) do
		if v3 ~= LocalPlayer and v3.Character then
			RigDresser.SetCharacterVisible(v3.Character, p, true)
		end
	end
end

local function makeDust(position, p, value, value2, folder)
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.Transparency = 1
	part.Size = Vector3.new(1, 1, 1)
	part.Position = position
	part.Parent = folder or workspace
	local particleEmitter = Instance.new("ParticleEmitter")
	particleEmitter.Texture = "rbxasset://textures/particles/smoke_main.dds"
	particleEmitter.Color = ColorSequence.new(p or Color3.fromRGB(200, 190, 170))
	particleEmitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, value2 or 1.5),
		NumberSequenceKeypoint.new(1, (value2 or 1.5) * 2.2)
	})

	particleEmitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.3),
		NumberSequenceKeypoint.new(1, 1)
	})
	particleEmitter.Lifetime = NumberRange.new(0.5, 1)
	particleEmitter.Speed = NumberRange.new(6, 14)
	particleEmitter.SpreadAngle = Vector2.new(70, 70)
	particleEmitter.EmissionDirection = Enum.NormalId.Top
	particleEmitter.Rate = 0
	particleEmitter.Parent = part
	particleEmitter:Emit(value or 25)
	task.delay(2, function()
		part:Destroy()
	end)
end

local function statRowRect(value)
	local statsGui = LocalPlayer.PlayerGui:FindFirstChild("StatsGui")
	local statsGuiContainer = statsGui and statsGui:FindFirstChild("Container")
	local child = statsGuiContainer and statsGuiContainer:FindFirstChild(value or "ThrowPowerDisplay")

	if not child or not child.Visible or child.AbsoluteSize.X < 1 then
		return nil
	end

	local v3 = statsGui.IgnoreGuiInset and Vector2.zero

	if not v3 then
		local GuiService = game:GetService("GuiService")
		v3 = GuiService:GetGuiInset()
	end

	return {
		Row = child,
		Position = child.AbsolutePosition + v3,
		Size = child.AbsoluteSize
	}
end

local function makeStatDisplay(parent2, data, p, value)
	if not data then
		return nil
	end

	local clone = data.Row:Clone()

	for _, uiScale in ipairs(clone:GetDescendants()) do
		if not (uiScale.Name == "PowerCog" or uiScale.Name == "PowerCogBadge" or uiScale.Name == "BoostBadge" or uiScale:IsA("UIScale")) then
			continue
		end

		uiScale:Destroy()
	end

	clone.Name = value or "ThrowPower"
	clone.AnchorPoint = Vector2.zero
	clone.Position = UDim2.fromOffset(data.Position.X, data.Position.Y)
	clone.Size = UDim2.fromOffset(data.Size.X, data.Size.Y)
	clone.Visible = true
	local valueLabel = clone:FindFirstChild("ValueLabel")

	if valueLabel then
		valueLabel.Text = tostring(p)
	end

	clone.Parent = parent2
	return clone
end

local function landingRing(landingPosition, folder)
	local part = Instance.new("Part")
	part.Shape = Enum.PartType.Cylinder
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.Material = Enum.Material.Neon
	part.Color = Color3.new(1, 1, 1)
	part.Transparency = 0.2
	part.Size = Vector3.new(0.2, 1, 1)
	part.CFrame = CFrame.new(landingPosition + Vector3.new(0, 0.15, 0)) * CFrame.Angles(0, 0, 1.5707963267948966)
	part.Parent = folder or workspace
	TweenService:Create(part, TweenInfo.new(0.55, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), {
		Size = Vector3.new(0.2, 14, 14),
		Transparency = 1
	}):Play()
	task.delay(0.7, function()
		part:Destroy()
	end)
end

local function runSequence(start)
	local maid = Janitor.new()
	local character = LocalPlayer.Character
	local humanoidRootPart = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	if not (humanoidRootPart and humanoid) then
		return false, "NoCharacter"
	end

	local screenGui = UIKit.ScreenGui("ThrowSequence", 150, true)
	maid:Add(screenGui)
	local folder = Instance.new("Folder")
	folder.Name = "ThrowSequence_" .. LocalPlayer.Name
	folder.Parent = workspace
	maid:Add(folder)

	Movement.Lock()
	maid:Add(function()
		Movement.Unlock()
	end)

	local v3 = statRowRect("ThrowPowerDisplay")
	local v4 = math.max(0, (math.floor(tonumber(start.Saved) or 0)))
	local v5 = v4 > 0 and statRowRect("LuckyThrowsDisplay") or nil

	HUDController.SetGameplayVisible(false, { AdminAbuseEffects = true })
	maid:Add(function()
		HUDController.SetGameplayVisible(true)
	end)
	ScreenFX.Cover(Color3.new(0, 0, 0))

	local launchPosition = AreaUtil.GetLaunchPosition()
	local v6 = humanoid.HipHeight + humanoidRootPart.Size.Y / 2
	local cframe = CFrame.lookAt(
		launchPosition + Vector3.new(0, v6 + 0.1, 0),
		launchPosition + Vector3.new(0, v6 + 0.1, -10)
	)

	humanoidRootPart.Anchored = true
	humanoidRootPart.CFrame = cframe
	RigDresser.SetCharacterVisible(character, false, true)
	setOtherPlayersVisible(false)
	maid:Add(function()
		RigDresser.SetCharacterVisible(character, true, true)
		setOtherPlayersVisible(true)
	end)

	-- R15: Player_Throw is authored for the R15 skeleton, so the throw rig must be R15 too.
	-- Add Rigs.ThrowRigR15 if you want a dedicated rig; otherwise the R15 training rig is reused.
	local rigs = ReplicatedStorage.Rigs
	local clone = (rigs:FindFirstChild("ThrowRigR15") or rigs.PullUpRig):Clone()
	RigDresser.PrepareRig(clone)
	RigDresser.Dress(clone, character)
	clone:PivotTo((CFrame.lookAt(launchPosition + Vector3.new(0, 3, 0), launchPosition + Vector3.new(0, 3, -10))))
	clone.Parent = folder
	local humanoidRootPart2 = clone.HumanoidRootPart
	local rightArm = clone:FindFirstChild("RightHand") or clone:FindFirstChild("Right Arm")

	-- keep the arm-swing trails that live on the old R6 "Right Arm" (Trail + Attachment0/1)
	local oldArm = rigs:FindFirstChild("ThrowRig") and rigs.ThrowRig:FindFirstChild("Right Arm")
	if rightArm and rightArm.Name == "RightHand" and oldArm then
		local armCopy = oldArm:Clone()
		for _, child in ipairs(armCopy:GetChildren()) do
			if child:IsA("Trail") then
				child.Parent = rightArm
			elseif child:IsA("Attachment") and (child.Name == "Attachment0" or child.Name == "Attachment1") then
				child.CFrame = CFrame.new(0, -0.15, child.CFrame.Z)
				child.Parent = rightArm
			end
		end
		armCopy:Destroy()
	end

	local v7 = FoodsConfig.Get(start.FoodIndex) or FoodsConfig.Get(1)

	local food = FootballerUtil.CreateFood(v7.ModelName)
	local v8, heartbeatConnection

	if food then
		FootballerUtil.ScaleFoodToLongest(food, GameConfig.Plot.HandFoodSize)
		FoodFX.Apply(food)
		v8 = FootballerUtil.GetFoodLongest(food) / 2
		local rightGripAttachment = rightArm and rightArm:FindFirstChild("RightGripAttachment")
		local v9 = (rightGripAttachment and rightGripAttachment.CFrame or CFrame.new(0, -1, 0)) * CFrame.new(0, -0.2, -0.3) * CFrame.Angles(-0.3490658503988659, 0.6108652381980153, 0)
		food:PivotTo(rightArm.CFrame * v9)
		food.Parent = folder
		heartbeatConnection = RunService.Heartbeat:Connect(function()
			if rightArm and rightArm.Parent and food.Parent then
				food:PivotTo(rightArm.CFrame * v9)
			end
		end)
		maid:Add(heartbeatConnection)
	else
		v8 = 0.8
	end

	CameraRig.Take()
	maid:Add(function()
		CameraRig.Release()
	end)
	CameraRig.SetHandheld(0.7)
	local function shotBehind(p)
		local cframe2 = humanoidRootPart2.CFrame
		local v9 = cframe2 * CFrame.new(3.2 - p * 0.05, 2.4, 7.5)
		local v10 = cframe2.Position + cframe2.LookVector * 14 + Vector3.new(0, 0.5, 0)
		return CFrame.lookAt(v9.Position, v10), 62
	end

	CameraRig.SetShot(shotBehind)
	ScreenFX.FadeIn(GameConfig.Sequence.FadeIn)

	local statDisplay = makeStatDisplay(screenGui, v3, start.Power or 0, "ThrowPower")

	if statDisplay then
		UIKit.PopIn(statDisplay, 0.35, 0.6)
	end

	local statDisplay2 = makeStatDisplay(screenGui, v5, v4, "LuckyThrows")

	if statDisplay2 then
		UIKit.PopIn(statDisplay2, 0.35, 0.6)
	end

	local meter = ThrowMeter.new(screenGui)
	local v9 = SuperThrow.Begin({
		Gui = screenGui,
		Meter = meter,
		Rig = clone,
		Food = food,
		Folder = folder,
		Launch = launchPosition,
		Start = start
	})

	maid:Add(function()
		v9:Destroy()
	end)

	function v9.OnUsedSaved()
		local v10 = statDisplay2
		local valueLabel = v10 and v10:FindFirstChild("ValueLabel")

		if not valueLabel then
			return
		end

		valueLabel.Text = tostring((math.max(0, v4 - 1)))
		UIKit.Punch(v10, 0.2, 0.5)
	end
	local v10 = meter:Run()
	v9:MeterDone()
	local begin = start.RingRush and RingRushFlight.BeginAsync() or nil
	local v11

	if begin then
		v11 = { Ok = true }
	else
		v11 = Remotes.Invoke("Throw_Resolve", v10)

		if v11.Ok then
			v9:Resolved(v11)

			task.spawn(AnimationLibrary.EnsureFootballerClips, v11.ModelName)
		else
			meter:Destroy()
			maid:Cleanup()
			return false, v11.Reason
		end
	end

	CameraRig.SetHandheld(0.5)
	task.delay(0.45, function()
		meter:Hide()
	end)
	ScreenFX.ShowBars(0.4)
	task.wait(0.35)

	local v12 = AnimationLibrary.Play(clone, AnimationLibrary.GetThrowId(), {
		Looped = false,
		FadeTime = 0.05,
		Priority = Enum.AnimationPriority.Action
	})

	local count = 0

	local v13 = false

	local function shotFront(p)
		local cframe2 = humanoidRootPart2.CFrame
		local v14 = cframe2 * CFrame.new(-2.2 + p * 0.4, 0.9 + p * 0.2, -7.5)
		return CFrame.lookAt(v14.Position, cframe2.Position + Vector3.new(0, 0.6, 0)), 60
	end

	local function shotOrbit(p)
		local cframe2 = humanoidRootPart2.CFrame
		local v14 = -2.6179938779914944 + p * 4.2
		local v15 = 7.5 - math.min(p, 0.5) * 1.5
		local vectorToWorldSpace = cframe2:VectorToWorldSpace((Vector3.new(math.sin(v14) * v15, 2.6, math.cos(v14) * v15)))

		return CFrame.lookAt(cframe2.Position + vectorToWorldSpace, cframe2.Position + Vector3.new(0, 1.2, 0)), 66
	end

	if v12 then
		maid:Add(v12:GetMarkerReachedSignal("Smash"):Connect(function()
			count += 1

			if count == 1 then
				CameraRig.BlendTo(shotFront, 0.28, Enum.EasingStyle.Quart)
				CameraRig.Shake(1.1, 0.45, 20)
				Sounds.Play("GroundSmash")
				Sounds.Play("CameraWhoosh", { Volume = 0.4 })
				makeDust(launchPosition + humanoidRootPart2.CFrame.LookVector * 1.5, nil, 30, 1.6, folder)
				CameraRig.PunchFOV(-6, 0.05, 0.35)
			else
				CameraRig.Shake(0.6, 0.3, 22)
				Sounds.Play("GroundSmash", { Volume = 0.6, Pitch = 1.15 })
				makeDust(launchPosition + humanoidRootPart2.CFrame.LookVector * 1.2, nil, 16, 1.2, folder)
				task.delay(0.05, function()
					CameraRig.BlendTo(shotOrbit, 0.3, Enum.EasingStyle.Sine)
					Sounds.Play("SpinWhoosh")
				end)
			end
		end))
		maid:Add(v12:GetMarkerReachedSignal("Throw"):Connect(function()
			v13 = true
		end))
	end

	local lastTime = os.clock()

	while not v13 and os.clock() - lastTime < 1.15 do
		task.wait()
	end

	local v14 = { statDisplay or false, statDisplay2 or false }

	for _, v15 in ipairs(v14) do
		if v15 then
			UIKit.PopOut(v15, 0.22, 0.5).Completed:Once(function()
				v15:Destroy()
			end)
		end
	end

	statDisplay2 = nil

	if begin then
		if heartbeatConnection then
			heartbeatConnection:Disconnect()
		end

		Sounds.Play("ThrowWhoosh")
		CameraRig.PunchFOV(10, 0.05, 0.5)
		ScreenFX.HideBars(0.45)
		return RingRushFlight.RunAsync({
			Gui = screenGui,
			Folder = folder,
			Food = food,
			Launch = launchPosition,
			Begin = begin,
			Janitor = maid,
			Character = character,
			Root = humanoidRootPart
		})
	else
		local landingPosition = v11.LandingPosition

		if heartbeatConnection then
			heartbeatConnection:Disconnect()
		end

		local position = food and food:GetPivot().Position or launchPosition + Vector3.new(0, 4, -2)

		local v15 = CFrame.identity

		if v7.Rest then
			v15 = CFrame.Angles(math.rad(v7.Rest[1] or 0), math.rad(v7.Rest[2] or 0), (math.rad(v7.Rest[3] or 0)))
		end

		local v16 = v8 * 1.8

		if food then
			local extentsSize = food:GetExtentsSize()
			v16 = math.abs(v15.XVector.Y) * extentsSize.X + math.abs(v15.YVector.Y) * extentsSize.Y + math.abs(v15.ZVector.Y) * extentsSize.Z
		end

		local v17 = landingPosition + Vector3.new(0, v16 / 2 + 0.05, 0)
		local flightTime = v11.FlightTime or ProjectileMath.FlightTime(v11.Distance or 55)
		local arc = ProjectileMath.CreateArc(position, v17, flightTime)
		local trail

		if food then
			local primaryPart = food.PrimaryPart
			local attachment = Instance.new("Attachment")
			attachment.Position = Vector3.new(0, v8 * 0.5, 0)
			attachment.Parent = primaryPart
			local attachment2 = Instance.new("Attachment")
			attachment2.Position = Vector3.new(0, -v8 * 0.5, 0)
			attachment2.Parent = primaryPart
			trail = Instance.new("Trail")
			trail.Attachment0 = attachment
			trail.Attachment1 = attachment2
			trail.Lifetime = 0.35
			trail.LightEmission = 0.6
			trail.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(255, 240, 180))
			trail.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.2),
				NumberSequenceKeypoint.new(1, 1)
			})

			trail.WidthScale = NumberSequence.new(1, 0)
			trail.Parent = primaryPart
		end

		v9:Released(trail)
		Sounds.Play("ThrowWhoosh")
		CameraRig.PunchFOV(10, 0.05, 0.5)
		CameraRig.Shake(0.5, 0.25, 24)
		ScreenFX.HideBars(0.45)
		local v18 = Sounds.Loop("WindLoop", { Volume = 0 })
		maid:Add(function()
			if v18 then
				v18:Stop(0.2)
			end
		end)

		local v19 = LuckMeter.new(screenGui)
		maid:Add(function()
			v19:Destroy()
		end)

		local v20 = AreaBanner.new(screenGui)
		maid:Add(function()
			v20:Destroy()
		end)
		local zStart = AreaUtil.Get(1).ZStart

		local position2 = CameraRig.GetCFrame().Position
		local lastTime2 = os.clock()

		FogController.BeginFlight(arc, lastTime2)
		maid:Add(function()
			FogController.EndFlight()
		end)

		local function shotChase(_)
			local v21 = math.clamp(os.clock() - lastTime2, 0, arc.Duration)
			local positionAt = arc:PositionAt(v21)
			local velocityAt = arc:VelocityAt(v21)
			local unit = velocityAt.Magnitude > 0.01 and velocityAt.Unit or Vector3.new(0, 0, -1)
			local vector3 = Vector3.new(unit.X, 0, unit.Z)
			local unit2 = (vector3.Magnitude < 0.01 and Vector3.new(0, 0, -1) or vector3).Unit
			local v22 = v21 / arc.Duration
			local v23 = 9 + v22 * 6
			local v24 = 3.5 + v22 * 3
			local v25 = positionAt - unit2 * v23 + Vector3.new(0, v24, 0) - unit * 2

			position2 = position2:Lerp(v25, 0.49930672382821006)
			return CFrame.lookAt(position2, positionAt + unit * 4), math.clamp(velocityAt.Magnitude * 0.12, 0, 16) + 66
		end

		CameraRig.BlendTo(shotChase, 0.35, Enum.EasingStyle.Sine)
		local total = 0

		while true do
			local v21 = os.clock() - lastTime2

			if arc.Duration <= v21 then
				break
			end

			local positionAt = arc:PositionAt(v21)

			if food then
				total += 7 / 60
				food:PivotTo(CFrame.new(positionAt) * CFrame.Angles(total * 0.7, total, total * 0.3))
			end

			v19:SetDistance(launchPosition.Z - positionAt.Z)

			if positionAt.Z <= zStart then
				v20:SetArea(AreaUtil.GetAreaIndexForZ(positionAt.Z))
			end

			if v18 then
				local magnitude = arc:VelocityAt(v21).Magnitude
				v18:SetVolume((math.clamp(magnitude / 90, 0.1, 0.7)))
				v18:SetPitch(math.clamp(magnitude / 120, 0, 0.5) + 0.85)
			end

			task.wait()
		end

		if food then
			food:PivotTo(CFrame.new(v17) * CFrame.Angles(0, total, 0) * v15)

			if trail then
				trail.Enabled = false
			end
		end

		if v18 then
			v18:Stop(0.3)
		end

		v19:SetDistance(v11.ForwardDistance or launchPosition.Z - landingPosition.Z)
		v19:Lock()
		v20:SetArea(v11.AreaIndex)
		local v21 = math.clamp((v11.Distance or 55) / 400, 0, 1)
		Sounds.Play("LandingHard", {
			Volume = v21 * 0.4 + 0.8,
			Pitch = 0.95 - v21 * 0.25
		})

		Sounds.Play("FOVImpact", { Volume = 0.5 })
		CameraRig.Shake(v21 * 0.6 + 0.9, 0.5, 18)
		CameraRig.PunchFOV(-8, 0.05, 0.4)
		makeDust(landingPosition, nil, 35, 1.8, folder)
		landingRing(landingPosition, folder)
		local landed = v9:Landed(landingPosition)

		if food then
			task.spawn(function()
				local v22 = CFrame.new(v17) * CFrame.Angles(0, total, 0) * v15
				local v23 = CFrame.new(v17 + Vector3.new(0, 1.6, 0)) * CFrame.Angles(0, total + 0.6, 0.3) * v15
				local v24 = CFrame.new(v17) * CFrame.Angles(0, total + 0.9, 0) * v15
				local function ease(p, p2, p3, p4, out)
					local lastTime3 = os.clock()

					while food.Parent do
						local v25 = math.clamp((os.clock() - lastTime3) / p3, 0, 1)
						food:PivotTo(p:Lerp(p2, TweenService:GetValue(v25, p4, out)))

						if v25 >= 1 then
							break
						end

						task.wait()
					end
				end
				ease(v22, v23, 0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
				ease(v23, v24, 0.22, Enum.EasingStyle.Bounce, Enum.EasingDirection.Out)
			end)
		end

		local cframe2 = CameraRig.GetCFrame()
		CameraRig.BlendTo(function(p)
			local v22 = landingPosition + Vector3.new(0, 0.5, 0)
			local v23 = cframe2.Position + Vector3.new(0, p * 0.4, 0)
			return CFrame.lookAt(v23, v22), 60
		end, 0.4, Enum.EasingStyle.Sine)
		task.wait(0.75 + landed)
		v19:FadeOut(0.25)
		v20:FadeOut(0.25)
		ScreenFX.FadeOut(Color3.new(0, 0, 0), 0.3)
		HUDController.HideKept("AdminAbuseEffects")
		local owned = false

		for _, v22 in pairs(DataController:Get("Footballers") or {}) do
			if v22.ModelName == v11.ModelName then
				owned = true
				break
			end
		end

		RevealSequence.Run({
			Gui = screenGui,
			Folder = folder,
			Result = v11,
			FoodPart = food,
			FoodPosition = landingPosition,
			Area = AreaUtil.Get(v11.AreaIndex),
			CanSkip = v11.CanSkip == true,
			Owned = owned
		})

		Sounds.Play("CameraWhoosh", { Volume = 0.6, Pitch = 0.9 })
		CameraRig.PunchFOV(14, 0.25, 0.1)
		ScreenFX.FadeOut(Color3.new(1, 1, 1), 0.35)
		ScreenFX.SetVignette(0, 0.1)
		ScreenFX.SetTint(Color3.new(0, 0, 0), 0, 0.1)

		local plotIndex = LocalPlayer:GetAttribute("PlotIndex")
		local child = plotIndex and workspace.Plots:FindFirstChild((tostring(plotIndex)))
		humanoidRootPart.Anchored = false

		if child then
			local v22 = child.Position + GameConfig.Plot.EntranceOffset
			character:PivotTo(CFrame.lookAt(v22, v22 + Vector3.new(0, 0, 1)))
		end

		local v22 = Remotes.Invoke("Throw_Complete")
		maid:Cleanup()
		CameraRig.Release()

		local currentCamera = workspace.CurrentCamera
		currentCamera.CameraType = Enum.CameraType.Custom

		if child then
			currentCamera.CFrame = CFrame.lookAt(
				humanoidRootPart.Position + Vector3.new(0, 6, -12),
				humanoidRootPart.Position + Vector3.new(0, 2, 10)
			)
		end

		task.wait(0.15)
		ScreenFX.FadeIn(0.6)
		ThrowController.Finished:Fire(v11)
		return true, v22
	end
end

local function pushBack(humanoidRootPart, humanoid)
	if not (starterArea and z) then
		return
	end

	local position = starterArea.Position
	local halfSize = starterArea.Size / 2
	local vector3 = Vector3.new(
		math.clamp(humanoidRootPart.Position.X, position.X - halfSize.X + 2, position.X + halfSize.X - 2),
		position.Y + halfSize.Y + humanoid.HipHeight + humanoidRootPart.Size.Y / 2 + 0.1,
		z + 4
	)
	humanoidRootPart.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
	humanoidRootPart.CFrame = CFrame.lookAt(vector3, vector3 + Vector3.new(0, 0, 1))
end

local function cleanupFailedThrow()
	pcall(SuperThrow.Abort)
	pcall(ScreenFX.Reset)
	pcall(CameraRig.Release)
	pcall(FogController.EndFlight)
	pcall(HUDController.SetGameplayVisible, true)
	pcall(Movement.Unlock)
	local character = LocalPlayer.Character

	if character then
		pcall(RigDresser.SetCharacterVisible, character, true, true)
		local humanoidRootPart = character:FindFirstChild("HumanoidRootPart")

		if humanoidRootPart then
			humanoidRootPart.Anchored = false
		end
	end

	pcall(setOtherPlayersVisible, true)
	local child = workspace:FindFirstChild("ThrowSequence_" .. LocalPlayer.Name)

	if child then
		child:Destroy()
	end

	local throwSequence = LocalPlayer.PlayerGui:FindFirstChild("ThrowSequence")

	if throwSequence then
		throwSequence:Destroy()
	end

	local luckyCatch = LocalPlayer.PlayerGui:FindFirstChild("LuckyCatch")

	if luckyCatch then
		luckyCatch:Destroy()
	end

	Remotes.Invoke("Throw_Cancel")
end

local thread = nil
local v3 = nil

function ThrowController.Start()
	if v or ClientState.Busy or ClientState.OfflineOpen then
		return
	end

	local character = LocalPlayer.Character
	local humanoidRootPart = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	if not (humanoidRootPart and humanoid) then
		return
	end

	v = true
	thread = coroutine.running()
	v3 = character
	ClientState.Busy = "Throw"

	Movement.Lock()
	humanoidRootPart.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
	humanoidRootPart.Anchored = true
	Sounds.Play("CameraWhoosh", { Volume = 0.5 })
	MusicController.Play("Throw")
	local v4 = nil
	task.spawn(function()
		v4 = Remotes.Invoke("Throw_Start")
	end)
	ScreenFX.FadeOut(Color3.new(0, 0, 0), GameConfig.Sequence.FadeOut)
	local lastTime = os.clock()

	while not v4 and os.clock() - lastTime < 10 do
		task.wait()
	end

	if not v4 then
		task.spawn(Remotes.Invoke, "Throw_Cancel")
		v4 = { Ok = false, Reason = "Timeout" }
	end

	if v4.Ok then
		local success, result, v5 = pcall(runSequence, v4)

		if not success or result == false then
			result = success and v5 or result
			warn("[ThrowController] Sequence failed: " .. tostring(result))
			cleanupFailedThrow()
		end

		v = false
		thread = nil
		v3 = nil
		ClientState.Busy = nil
	else
		humanoidRootPart.Anchored = false

		if character.Parent then
			pushBack(humanoidRootPart, humanoid)
		end

		Movement.Unlock()
		v = false
		ClientState.Busy = nil
		v2 = os.clock() + 1

		if v4.Reason == "Training" then
			HUDController.Notify("Finish training first!", "Info")
		end

		ScreenFX.FadeIn(0.25)
	end
end

local function checkLostCharacter()
	if not v or not thread or not v3 or coroutine.status(thread) == "dead" then
		return
	end

	local humanoid = v3:FindFirstChildOfClass("Humanoid")

	if LocalPlayer.Character == v3 and v3.Parent and humanoid and humanoid.Health > 0 then
		return
	end

	v3 = nil
	pcall(task.cancel, thread)
end

local function checkDeadThrow()
	checkLostCharacter()

	if not v or not thread or coroutine.status(thread) ~= "dead" then
		return
	end

	warn("[ThrowController] The throw's script died half way - cleaning up")
	thread = nil
	task.spawn(function()
		cleanupFailedThrow()
		v = false

		if ClientState.Busy == "Throw" then
			ClientState.Busy = nil
		end
	end)
end

local v4 = nil
local function checkStuckHatch()
	if ClientState.Busy ~= "Hatch" then
		v4 = nil
		return
	end

	v4 = v4 or os.clock()

	if os.clock() - v4 < 45 or LocalPlayer.PlayerGui:FindFirstChild("EggHatch") then
		return
	end

	warn("[ThrowController] A hatch stayed busy without its screen - freeing the player")
	v4 = nil
	ClientState.Busy = nil
	pcall(CameraRig.Release)
	pcall(Movement.Unlock)
	pcall(HUDController.SetGameplayVisible, true)
end

local function pollLine()
	checkDeadThrow()
	checkStuckHatch()

	if v or not (starterArea and z) then
		return
	end

	local character = LocalPlayer.Character
	local humanoidRootPart = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	if not humanoidRootPart or not humanoid or humanoid.Health <= 0 or humanoidRootPart.Anchored then
		return
	end

	local position = humanoidRootPart.Position
	local z2 = position.Z

	if z <= z2 then
		return
	end

	local position2 = starterArea.Position
	local halfSize = starterArea.Size / 2
	local v5

	if math.abs(position.X - position2.X) <= halfSize.X + 0.5 and position.Z >= position2.Z - halfSize.Z - 0.5 then
		v5 = position.Y >= position2.Y + halfSize.Y - 3
	else
		v5 = false
	end

	if v5 and not (ClientState.Busy or ClientState.OfflineOpen or os.clock() < v2) then
		task.spawn(ThrowController.Start)
	else
		pushBack(humanoidRootPart, humanoid)
	end
end

function ThrowController.Init()
	task.spawn(function()
		starterArea = workspace:WaitForChild("StarterArea")
		local crossLine = starterArea:WaitForChild("CrossLine", 10)
		z = crossLine and crossLine.Position.Z or starterArea.Position.Z + starterArea.Size.Z / 2

		if crossLine then
			crossLine.CanTouch = false
		end

		RunService.Heartbeat:Connect(pollLine)
	end)
end

return ThrowController