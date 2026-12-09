# ATOM Language Examples

**Status legend**
- EXECUTABLE: syntax supported by the existing v0.2 reference compiler path and tested in this mission.
- PROPOSED: future localized syntax illustration; not accepted by the current parser.

## 1. Function call and arithmetic — EXECUTABLE

~~~atom
fn add(a: Int, b: Int) -> Int {
  let total: Int = a + b
  return total
}

fn twice(x: Int) -> Int {
  return add(x, x)
}
~~~

Expected: entry twice with argument 21 returns 42.

## 2. Operator precedence — EXECUTABLE

~~~atom
fn calculate() -> Int {
  return 1 + 2 * 3
}
~~~

Expected: 7. Multiplication binds more tightly than addition.

## 3. Conditional — EXECUTABLE

~~~atom
fn absolute(x: Int) -> Int {
  if (x < 0) {
    return -x
  } else {
    return x
  }
}
~~~

Expected: absolute(-8) = 8; absolute(8) = 8.

## 4. Counted loop — EXECUTABLE

~~~atom
fn sum_to(n: Int) -> Int {
  let total: Int = 0
  for (let i: Int = 1; i <= n; i = i + 1) {
    total = total + i
  }
  return total
}
~~~

Expected: sum_to(5) = 15. The loop is compiled through the structured CFG path.

## 5. Unicode identifiers — EXECUTABLE after identifier-mark support

~~~atom
fn بِسْم(x: Int) -> Int {
  return x + 1
}

fn যোগফল(x: Int) -> Int {
  return بِسْم(x)
}
~~~

Expected: calling যোগফল(41) returns 42. Keywords remain English in this reference frontend; only identifiers are localized.

## 6. Bengali surface syntax — PROPOSED, NOT EXECUTABLE

~~~atom
কাজ যোগফল(ক: পূর্ণসংখ্যা, খ: পূর্ণসংখ্যা) -> পূর্ণসংখ্যা {
  ধরি মোট: পূর্ণসংখ্যা = ক + খ
  ফেরত মোট
}
~~~

This example illustrates a possible Bengali frontend. The exact keyword/type vocabulary, punctuation, grammar, and diagnostic wording require a separate Bengali language design. The current parser will reject this source.

## 7. Arabic surface syntax — PROPOSED, NOT EXECUTABLE

~~~atom
دالة مجموع(أ: عدد_صحيح، ب: عدد_صحيح) -> عدد_صحيح {
  دع الناتج: عدد_صحيح = أ + ب
  أرجع الناتج
}
~~~

This example illustrates a possible Arabic frontend. The grammar must decide Arabic comma handling, RTL editor presentation, morphology, and keyword policy. The current parser will reject this source.

## 8. Explicitly rejected examples

- Using an Int where Bool is required.
- Returning Bool from an Int function.
- Calling a function with the wrong argument count or types.
- Reading a local before initialization.
- Bidi override/isolate controls in executable source.
- Integer overflow, division by zero, instruction-budget exhaustion, or excessive call depth.

## 9. Reproducibility rule

Every EXECUTABLE example must have a test asserting parse, type-check, compile, runtime result, and relevant negative behavior. A PROPOSED example must never be represented as passing parser or runtime tests.
