-- lean: accept
syntax "probe_term" : term
macro_rules | `(probe_term) => `(true)
def probe := probe_term
