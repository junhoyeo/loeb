-- lean: accept
theorem probeApply (h : True → False) : False := by apply h; exact True.intro
