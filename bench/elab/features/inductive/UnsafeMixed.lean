-- lean: reject
mutual
unsafe inductive A where
  | a
inductive B where
  | b
end
