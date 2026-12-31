import Init

namespace TermDoFixture

def single : Option Nat := do return 1
def branch (b : Bool) : Option Nat := do
  if b then return 0 else return 1

end TermDoFixture
