---
slug: /comments
---

# Comments

Comments are notes in your code that the compiler ignores. A line comment starts with `//` and continues until the end of the line, and a block comment is surrounded by `/*` and `*/`:

```rue
// The most that can be spent at once
const LIMIT: Int = 1000;

fn main(amount: Int, fee: Int) -> Int {
    /* The fee is paid separately,
       so it isn't part of the limit */
    assert amount <= LIMIT; // Raises if it's over
    amount + fee
}
```

Block comments can be nested, so you can comment out code that already has one in it.

## Doc Comments

A comment that starts with three slashes (`///`) documents the declaration below it. You can write them for functions, constants, type aliases, modules, structs, enums, enum variants, and the fields of structs and variants:

```rue
/// A payment to a single puzzle hash.
struct Payment {
    /// The puzzle hash that receives the payment.
    puzzle_hash: Bytes32,
    /// The amount to pay, in mojos.
    amount: Int,
}

/// The total amount of the payments.
///
/// This is `0` if there aren't any.
fn total(payments: List<Payment>) -> Int {
    for payment in payments fold sum = 0 { sum + payment.amount }
}
```

The text is Markdown. An empty `///` line starts a new paragraph.

:::info[Unreleased]
In Rue 0.13.1, these are treated the same as any other comment. Showing them in the editor and checking for them with a lint aren't in a release yet. See [Unreleased Features](/docs/installation.md#unreleased-features).
:::

The [language server](/docs/installation.md#editor-support) shows the documentation when you hover over a name, in completions, and in signature help. Everything in the [standard library](/docs/standard-library.md) and all of the [builtins](/docs/builtins.md) are documented in the same way.

Doc comments have to be directly above the declaration, although they can come before or after its attributes. A blank line or another kind of comment in between separates them from it, and a `///` at the end of a line of code doesn't document anything. A comment that starts with four or more slashes is a normal comment.

You can't document the parameters of a function separately, so describe them in the function's own documentation.

### Missing Documentation

If your project has code that others use, you can enable the `missing_docs` [lint](/docs/lints.md), which warns about exported items without documentation. It's allowed by default. For example, to enable it for a whole file:

```rue warn unreleased
#![warn(missing_docs)]

/// A point on a grid.
export struct Point {
    /// The distance across.
    x: Int,
    // Warning: Field `y` of exported struct `Point` has no documentation
    y: Int,
}
```

This includes the fields and variants of exported structs and enums. Re-exports and exported tests aren't checked.
