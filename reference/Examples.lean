/- Appended to Export.lean (see identity.blean for the exact stdout). -/
theorem BleanExport.polyId {α : Sort u} (P : α → Prop) (x : α) (h : P x) : P x := h

#blean_export BleanExport.polyId
