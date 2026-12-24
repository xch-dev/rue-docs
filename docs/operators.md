---
slug: /operators
---

# Operators

## Arithmetic

### Binary

| Op  | Example | Description                                            |
| --- | ------- | ------------------------------------------------------ |
| `+` | `1 + 2` | Adds two `Int` values and returns the sum.             |
| `-` | `1 - 2` | Subtracts two `Int` values and returns the difference. |
| `*` | `2 * 2` | Multiplies two `Int` values and returns the product.   |
| `/` | `4 / 2` | Divides two `Int` values and returns the quotient.     |
| `%` | `3 % 2` | Divides two `Int` values and returns the remainder.    |

Division rounds towards negative infinity, and the remainder has the same sign as the divisor. For example, `-200 / 3` is `-67`, and `-200 % 3` is `1`. You can use the [`divmod`](/docs/builtins.md#divmod) builtin to compute both at once. Dividing by zero raises an error.

Mainnet limits the length of the operands of `*`, `/` and `%` until hard fork 2. If your puzzle can be given long operands, see [Operand Limits](/docs/builtins.md#operand-limits).

:::note
The `+` operator can also be used with `Bytes` (or `String`) values to concatenate them together.

The `+` and `-` operators can be used with `PublicKey` or `Signature` values to perform BLS point addition and subtraction. The `*` operator can multiply a `PublicKey` or `Signature` by an `Int` scalar, with the point on the left (such as `public_key * 2`).
:::

### Unary

| Op  | Example | Description                                        |
| --- | ------- | -------------------------------------------------- |
| `+` | `+42`   | Has no effect, and is reported by a lint.          |
| `-` | `-42`   | Returns the negative equivalent of an `Int` value. |

:::note
The `-` operator can be used with `PublicKey` or `Signature` values to negate them.
:::

## Bitwise

| Op    | Example     | Description                                                                         |
| ----- | ----------- | ----------------------------------------------------------------------------------- |
| `<<`  | `42 << 2`   | Shifts the bits of the left hand side to the left.                                  |
| `>>`  | `42 >> 2`   | Shifts the bits of the left hand side to the right, preserving the sign.            |
| `>>>` | `42 >>> 2`  | Shifts the bits of the left hand side to the right, treating them as unsigned bits. |
| `~`   | `~42`       | Performs a bitwise NOT on the bits of the `Int` value.                              |
| `&`   | `42 & 100`  | Performs a bitwise AND on the bits of the `Int` values.                             |
| `\|`  | `42 \| 100` | Performs a bitwise OR on the bits of the `Int` values.                              |
| `^`   | `42 ^ 100`  | Performs a bitwise XOR on the bits of the `Int` values.                             |

:::info
The `>>>` operator is a logical shift. Since it treats the value as unsigned, shifting a negative number gives a positive result (for example, `-50 >>> 1` is `103`). It's useful for walking the bits of a path, such as in a merkle proof.
:::

## Logical

| Op     | Example           | Description                                                                              |
| ------ | ----------------- | ---------------------------------------------------------------------------------------- |
| `!`    | `!true`           | Returns `true` if `false`, and `false` if `true`.                                        |
| `&&`   | `true && false`   | Returns whether both `Bool` values are `true`, only evaluating the right side if needed. |
| `\|\|` | `true \|\| false` | Returns whether either `Bool` value is `true`, only evaluating the right side if needed. |
| `&`    | `true & false`    | Returns whether both `Bool` values are `true`, always evaluating both.                   |
| `\|`   | `true \| false`   | Returns whether either `Bool` value is `true`, always evaluating both.                   |

Both sides of each of these operators must be `Bool` values.

The `&&` and `||` operators short-circuit, so the right side is only evaluated if it's needed to determine the result. This makes them safe to use when the right side depends on the left side, such as `value is Int && value > 5`. However, short-circuiting can require extra branching in the generated code, although release builds leave it out where evaluating both sides is safe and cheaper.

The `&` and `|` operators on `Bool` values are compiled to the CLVM `all` and `any` operators, which always evaluate both sides. They are cheaper when both sides are simple and can't raise an error. If the right side can raise, the `bool_operator_may_raise` [lint](/docs/lints.md) warns, since it raises even when the left side already decides the result. It only looks for explicit checks such as `raise` and `assert`, rather than operations that can fail, such as a division. Use `&&` or `||` there instead:

```rue
fn is_positive(value: Int) -> Bool {
    assert value != 0;
    value > 0
}

fn main(enabled: Bool, value: Int) -> Bool {
    enabled && is_positive(value)
}
```

:::note
When the left side doesn't decide the result, `&&` and `||` return the right side's value as it is, while `&` and `|` always return `true` or `false`. This only makes a difference for a value that isn't actually `true` or `false` at runtime, such as an untrusted `Bool` parameter (see [Security](/docs/security.md#untrusted-values)).
:::

## Comparison

| Op   | Example  | Description                                                  |
| ---- | -------- | ------------------------------------------------------------ |
| `<`  | `1 < 2`  | If the left side is less than the right side.                |
| `>`  | `1 > 2`  | If the left side is greater than the right side.             |
| `<=` | `1 <= 2` | If the left side is less than or equal to the right side.    |
| `>=` | `1 >= 2` | If the left side is greater than or equal to the right side. |

:::note
The comparison operators can also be used with `Bytes` values, which compares them lexicographically. The byte-specific `>s` operator is used to implement this in [CLVM](https://chialisp.com/operators/#comparison).
:::

## Equality

| Op   | Example  | Description                                      |
| ---- | -------- | ------------------------------------------------ |
| `==` | `1 == 2` | If the left side is equal to the right side.     |
| `!=` | `1 != 2` | If the left side is not equal to the right side. |

Both sides must be `Int`, `Bytes` (including `Bytes32` and `String`), `Bool`, `PublicKey`, or `Signature` values of the same kind. Other atom types, such as `Atom` or `K1PublicKey`, need to be cast to `Bytes` first. Atoms are compared by their bytes, so an `Int` and a `Bytes` value need to be cast to the same type before they can be compared. Values of an [enum](/docs/type-system/enums.md) whose variants have no fields are atoms too, so they can be compared with each other.

To compare structs, pairs, or lists, use the [`deep_equal`](/docs/standard-library.md#utilities) function from the standard library, or compare their tree hashes.

## Precedence

Operators are listed from highest to lowest precedence. Operators with the same precedence are evaluated from left to right.

| Operators                           | Description                                              |
| ----------------------------------- | -------------------------------------------------------- |
| `f()`, `x[i]`, `.field`, `as`, `is` | Calls, indexing and slicing, field access, casts, guards |
| `!`, `-`, `+`, `~` (prefix)         | Unary operators                                          |
| `*`, `/`, `%`                       | Multiplicative                                           |
| `+`, `-`                            | Additive                                                 |
| `<<`, `>>`, `>>>`                   | Shifts                                                   |
| `&`                                 | Bitwise or logical AND                                   |
| `^`                                 | Bitwise XOR                                              |
| `\|`                                | Bitwise or logical OR                                    |
| `<`, `>`, `<=`, `>=`                | Comparison                                               |
| `==`, `!=`                          | Equality                                                 |
| `&&`                                | Short-circuiting AND                                     |
| `\|\|`                              | Short-circuiting OR                                      |

:::tip
Since `is` and `as` bind more tightly than prefix operators, `!value is Int` is parsed as `!(value is Int)`. Writing the parentheses explicitly makes this easier to read.

Also, the type after `is` or `as` can be a union, so `value is Int | other` is read as a guard against the type `Int | other`. Use parentheses when combining a guard or cast with `|`, such as `(value is Int) | (other is Int)`.

The `&` and `|` operators bind more tightly than comparisons, so `a > 0 & b > 0` is read as `a > (0 & b) > 0`, which doesn't compile. Write `(a > 0) & (b > 0)` instead.
:::

Indexing and slicing (`value[0]`, `value[1..4]`) apply to bytes, and are described in [Atoms](/docs/type-system/atoms.md). The `..` of a slice can only appear inside the brackets, so it isn't an operator of its own.
