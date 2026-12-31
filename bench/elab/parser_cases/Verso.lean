set_option doc.verso true

/-! # Header one

Some *bold* and _emph *nested* text_ and **double *inner* outer**.
Line two with `` `x `` and ``a `b` c`` and $`x^2` and $$`y`.

 1. first
 2. second
    continued

    nested para
    * inner
    * inner two
 3. third

* a
  - b
  - c

    d
* e
-/

/--
Text with [link](http://x.y) and [ref][name] and ![alt](img.png) and note[^n].
Escaped \* star, \_ under, tab	x.

[name]: http://example.com
[^n]: A footnote with `code`.

: term

  description here

: other
  term

  more

> quoted text
  continues

```
code here
  indented

last
```

  * list at indent
  * two
-/
def a := 1

/-- {name}`a` starts. {lean (type := "Nat")}`a` and {lit +flag -off}[some text `b`] {given}`n : Nat, m` -/
def b := 1

/-- unclosed *bold here -/
def c := 1

/-- brackets ] alone -/
def d := 1

/--
:::note "x" 12 (key := val) k := v
Inside
:::

{command foo}

last line
# Not a header?
-/
def e := 1

section
  /-- indented
  second line
  # Head
  third -/
  def f := 1
  /--
    More indent
    * l1
      l2
    * l3
  -/
  def g := 1
end
/--#bad header-/
def h := 1
/-- a! b $ c $$ d ![x -/
def i := 1
/--
1) one
2) two

10. ten
-/
def j := 1
/-- é *é* `é` -/
def k := 1
/-- -/
def l := 1
/-- x-/
def m := 1
/--
```lean (name := x)
def x := 1
```
text
-/
def n := 1
/-- a __b _c_ d__ e_f_g -/
def o := 1
/-- trailing
   -/
def p := 1
