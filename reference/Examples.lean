/- Appended to Export.lean (see identity.proof for the exact stdout). -/
theorem LoebExport.polyId {α : Sort u} (P : α → Prop) (x : α) (h : P x) : P x := h

#loeb_export LoebExport.polyId
