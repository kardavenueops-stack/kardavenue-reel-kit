# Sound pack (movement sounds only)
- fx/  = foley: grass footsteps (gstep0-6), paperswing, cardswish, cardswish_l, cardtap, plus synthesized extras (not used in final mix: world beds like wind/night/crowd were removed by request)
- sfx/ = transition + UI sounds: swoosh/whoosh on every cut, pop on card appear, n_mouse clicks (M.E.W), impact, flash, hl_sweep_*, comment pop
- foley.py regenerates synthesized fx; mix.py builds the soundtrack onto an already-rendered video (VO at full level + sfx; sound effects duck under the VO, no music bed; limiter) and muxes with ffmpeg -c:v copy.
Final rule: movement/transition sounds only. No crowd, wind, construction, chewing, or hammer-like footsteps. Keep levels low under the VO.
