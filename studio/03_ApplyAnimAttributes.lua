-- Writes the AnimationLibrary attribute convention onto target instances:
--   Anim_Idle / AnimLen_Idle, Anim_Walk / AnimLen_Walk, Anim_Attack / AnimLen_Attack
-- DRY_RUN is true by default: it only prints what it WOULD set.
-- The real AnimationLibrary was not available when this was written, so TARGETS must be set by
-- whoever knows which instances AnimationLibrary reads the attributes from.
local DRY_RUN = true
local CONFIG = require(script.Parent["02_AnimationConfig"]) -- or paste the table here
local TARGETS = {} -- TODO: e.g. { workspace.Animations, game.ServerStorage.PlayerModels.po_town_09 }

for _, inst in ipairs(TARGETS) do
	for name, cfg in pairs(CONFIG) do
		assert(cfg.Id ~= "" and cfg.Id:match("^rbxassetid://%d+$"), "missing/invalid id for " .. name)
		print(("%s %s: Anim_%s=%s AnimLen_%s=%.2f"):format(DRY_RUN and "[dry]" or "[set]", inst:GetFullName(), name, cfg.Id, name, cfg.Length))
		if not DRY_RUN then
			inst:SetAttribute("Anim_" .. name, cfg.Id)
			inst:SetAttribute("AnimLen_" .. name, cfg.Length)
		end
	end
end
