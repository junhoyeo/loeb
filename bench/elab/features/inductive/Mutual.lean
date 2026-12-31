-- lean: accept
mutual
  inductive A where | mk (x : B)
  inductive B where | done | mk (x : A)
end
