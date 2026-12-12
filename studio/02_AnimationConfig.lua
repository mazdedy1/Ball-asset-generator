-- Single source of truth for the football animation package.
-- Fill the three ids after uploading (animation_ids.json from the "Upload Football Animations" workflow).
-- Lengths are the exact KeyframeSequence lengths in seconds.
return {
	Idle   = { Id = "", Length = 2.0 }, -- looped,    priority Idle
	Walk   = { Id = "", Length = 1.0 }, -- looped,    priority Movement
	Attack = { Id = "", Length = 1.2 }, -- one-shot,  priority Action (kick)
}
