-- READ-ONLY. Paste into the Studio command bar (or run as a plugin).
-- Reports how the football player models are actually rigged, and groups them by skeleton signature.
-- Set CONTAINER to the Instance that holds the player models (Folder / Model / ServerStorage child...).
local CONTAINER = game:GetService("ServerStorage") -- TODO: point at your player-model folder
local EXPECTED = {"LowerTorso","UpperTorso","Head","LeftUpperArm","LeftLowerArm","LeftHand","RightUpperArm","RightLowerArm","RightHand",
	"LeftUpperLeg","LeftLowerLeg","LeftFoot","RightUpperLeg","RightLowerLeg","RightFoot"}

local groups, order = {}, {}
local function inspect(model)
	local motors, welds, parts = {}, 0, {}
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("Motor6D") then
			table.insert(motors, (d.Part0 and d.Part0.Name or "?") .. ">" .. (d.Part1 and d.Part1.Name or "?"))
		elseif d:IsA("WeldConstraint") or d:IsA("Weld") then welds += 1
		elseif d:IsA("BasePart") then parts[d.Name] = true end
	end
	table.sort(motors)
	local missing = {}
	for _, n in ipairs(EXPECTED) do if not parts[n] then table.insert(missing, n) end end
	local root = model.PrimaryPart and model.PrimaryPart.Name or (model:FindFirstChild("HumanoidRootPart") and "HumanoidRootPart") or "?"
	local sig = string.format("motors=%d welds=%d root=%s humanoid=%s animCtrl=%s animator=%s missingParts=[%s]\n      joints: %s",
		#motors, welds, root, tostring(model:FindFirstChildOfClass("Humanoid") ~= nil),
		tostring(model:FindFirstChildOfClass("AnimationController") ~= nil),
		tostring(model:FindFirstChildWhichIsA("Animator", true) ~= nil),
		table.concat(missing, ","), table.concat(motors, " "))
	if not groups[sig] then groups[sig] = {}; table.insert(order, sig) end
	table.insert(groups[sig], model.Name)
end

local n = 0
for _, m in ipairs(CONTAINER:GetChildren()) do if m:IsA("Model") then inspect(m); n += 1 end end
print(("Inspected %d models, %d distinct rig signature(s):"):format(n, #order))
for i, sig in ipairs(order) do
	print(("[%d] x%d  e.g. %s\n      %s"):format(i, #groups[sig], groups[sig][1], sig))
end
