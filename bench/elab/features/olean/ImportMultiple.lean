-- lean: accept
import Init.Data.List.Basic
import Init.Data.Option.Basic
def probe : List Bool → List (Option Bool) := List.map some
