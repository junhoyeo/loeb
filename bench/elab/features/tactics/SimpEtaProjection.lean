-- lean: accept
theorem probe {α : Type} (l : List α) : List.map (fun x => x.1) l.attach = l := by simp only [List.attach_map_subtype_val]
