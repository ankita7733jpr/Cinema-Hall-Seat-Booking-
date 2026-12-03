# Cinema Hall Seat Booking System (Python)

A beginner-friendly Python conversion of the original C program `cinema.c`.
It lets a user see a **5 × 6** grid of cinema seats, book a free seat, and
search for a seat. While doing this, it demonstrates three classic
programming concepts:

1. **2D arrays** — a grid stored as one flat, continuous block of memory.
2. **Linear search** — checking seats one by one until the target is found.
3. **Address calculation** — finding the memory address of a seat using the
   formula `base + row * COLS + col` (pointer arithmetic).

The program prints memory addresses on purpose. In Python the addresses will
be different on every run (the operating system randomises them), but the
important lesson is that the *calculated* address and the *real* address are
always identical.

---

## Table of contents

1. [Project files](#1-project-files)
2. [Requirements and how to run](#2-requirements-and-how-to-run)
3. [What the menu does](#3-what-the-menu-does)
4. [The big picture: how seats are stored](#4-the-big-picture-how-seats-are-stored)
5. [Line-by-line code walkthrough](#5-line-by-line-code-walkthrough)
   - [5.1 Header, import and constants (lines 1–25)](#51-header-import-and-constants-lines-125)
   - [5.2 `index_of` (lines 28–37)](#52-index_of-lines-2837)
   - [5.3 `initialize_seats` (lines 40–46)](#53-initialize_seats-lines-4046)
   - [5.4 `display_seats` (lines 49–67)](#54-display_seats-lines-4967)
   - [5.5 `is_valid_seat` (lines 70–75)](#55-is_valid_seat-lines-7075)
   - [5.6 `read_int` (lines 78–91)](#56-read_int-lines-7891)
   - [5.7 `linear_search_seat` (lines 94–114)](#57-linear_search_seat-lines-94114)
   - [5.8 `print_seat_address` (lines 117–140)](#58-print_seat_address-lines-117140)
   - [5.9 `book_seat` (lines 143–185)](#59-book_seat-lines-143185)
   - [5.10 `search_seat` (lines 188–222)](#510-search_seat-lines-188222)
   - [5.11 `main` and program start (lines 225–263)](#511-main-and-program-start-lines-225263)
6. [How linear search counts its steps](#6-how-linear-search-counts-its-steps)
7. [How the address calculation works](#7-how-the-address-calculation-works)
8. [Sample run](#8-sample-run)
9. [Error handling and edge cases](#9-error-handling-and-edge-cases)
10. [C vs Python: what changed and why](#10-c-vs-python-what-changed-and-why)
11. [Practice ideas](#11-practice-ideas)

---

## 1. Project files

```
cinema seat booking system/
├── cinema_booking.py   ← the Python program
└── README.md           ← this explanation file
```

The original `cinema.c` is **not** needed to run the Python version. It is
only useful for comparing the two languages.

---

## 2. Requirements and how to run

- Python **3.8 or newer** (tested on Python 3.14).
- No external packages. The only import is `ctypes`, which ships with Python.

Open a terminal in the project folder and run:

```bash
python cinema_booking.py
```

On Windows, if `python` is not recognised, try:

```bash
py cinema_booking.py
```

The program is interactive: it waits for you to type a menu number and press
**Enter**.

---

## 3. What the menu does

```
===== CINEMA HALL BOOKING SYSTEM =====
1. Display seats
2. Book a seat
3. Search a seat (Linear Search)
4. Exit
Enter your choice:
```

| Choice | Action |
|--------|--------|
| `1` | Shows the whole 5 × 6 seat map. `O` = free, `X` = booked. |
| `2` | Asks for a row and column, then books that seat if it is free. |
| `3` | Asks for a row and column, then reports whether it is free or booked. |
| `4` | Leaves the program. |
| anything else | Prints a warning and shows the menu again. |

Rows and columns are entered **starting from 1** (R1C1 is the top-left seat),
because that is friendlier for a person. Internally, Python lists and arrays
start at index `0`, so the program subtracts 1 before using the numbers.

---

## 4. The big picture: how seats are stored

The C declaration is:

```c
char hall[ROWS][COLS];   /* 5 rows × 6 columns = 30 chars */
```

Even though we *imagine* a grid, C stores it as **one continuous line of
bytes**, row after row:

```
Flat index :  0   1   2   3   4   5   6   7   8   9  10  11  ...  29
Memory     : [O] [O] [O] [O] [O] [O] [O] [O] [O] [O] [O] [O] ...  [O]
             └────────── Row 0 ──────────┘└────────── Row 1 ──────...
```

The Python version copies this idea exactly with a `bytearray`:

```python
hall = bytearray(ROWS * COLS)   # 30 bytes, all set to 0 at first
```

A `bytearray` is a mutable block of bytes, which is the closest Python
equivalent of C's `char` array. Each seat holds the **ASCII code** of a
character:

| Character | Meaning | ASCII code | Constant used |
|-----------|---------|-----------:|---------------|
| `O` | seat is available | 79 | `AVAILABLE` |
| `X` | seat is booked | 88 | `BOOKED` |

When the program prints a seat it converts the byte back to a letter with
`chr(...)`. When it needs to compare a seat it compares with `"O"` or `"X"`
(a one-character string).

Because the whole hall is one flat block, the position of any seat can be
computed with a single formula:

```
flat index = row * COLS + col
```

That formula is the heart of both the grid display and the address
calculation.

---

## 5. Line-by-line code walkthrough

> The line numbers below refer to `cinema_booking.py` exactly as shipped in
> this folder. Blank lines and separator comments are skipped when they are
> not important.

### 5.1 Header, import and constants (lines 1–25)

**Lines 1–14 — the module docstring**

```python
"""
============================================================
Cinema Hall Seat Booking System
Concepts used:
1. 2D array (stored row by row in one flat block of memory)
2. Linear search
3. Address calculation using pointer arithmetic
============================================================
...
"""
```

This is a *docstring*: text between triple quotes. Python ignores it when
running, and it documents the file. In the C version the same information was
a `/* ... */` comment block.

**Line 16 — `import ctypes`**

`ctypes` is a built-in Python library for working with C-style memory. We use
it to obtain the real memory address of a byte. Without it, Python does not
expose addresses of individual list items.

**Lines 18–20 — the grid size**

```python
ROWS = 5
COLS = 6
```

`ROWS` and `COLS` are constants (by convention, uppercase names mean "do not
change these while the program runs"). They replace C's
`#define ROWS 5` and `#define COLS 6`. Writing them once here means the grid
size can be changed in a single place.

**Lines 22–25 — seat symbols**

```python
AVAILABLE = ord("O")   # 79
BOOKED = ord("X")      # 88
```

`ord("O")` returns the numeric ASCII code of the letter `O` (79).
`ord("X")` returns 88. We store codes rather than letters because a
`bytearray` can only hold numbers from 0 to 255. This mirrors C, where
`hall[r][c]` holds a `char` that is really a small integer.

---

### 5.2 `index_of` (lines 28–37)

```python
def index_of(row, col):
    return row * COLS + col
```

- **Line 36** `def index_of(row, col):` defines a function named `index_of`
  that takes a row and a column. `def` is Python's version of a C function
  definition; no return-type keyword is needed.
- **Line 37** `return row * COLS + col` converts the 2D position into the
  flat position. For example, row `1`, column `2` gives `1 * 6 + 2 = 8`.
  That is the 9th byte of the hall.

This one-line function is used everywhere: initialising, displaying, booking,
searching, and computing addresses. Having it in one place guarantees every
part of the program uses the same row-major formula as C.

> **Row-major order** simply means "fill row 0 completely, then row 1, then
> row 2...". C uses row-major order for 2D arrays, so Python must match it for
> the addresses to line up the same way.

---

### 5.3 `initialize_seats` (lines 40–46)

```python
def initialize_seats(hall):
    for r in range(ROWS):
        for c in range(COLS):
            hall[index_of(r, c)] = AVAILABLE
```

- **Line 43** `def initialize_seats(hall):` defines the function. The `hall`
  parameter is the `bytearray` created later in `main`. Python passes the
  *same object* into the function (no copy), so changes made here are visible
  in `main`. This is similar to how a C array passed to a function is not
  copied either.
- **Line 44** `for r in range(ROWS):` loops `r = 0, 1, 2, 3, 4`. `range(5)`
  produces those five numbers.
- **Line 45** `for c in range(COLS):` is the inner loop over columns
  `0 … 5`. Together the two loops visit all 30 seats.
- **Line 46** `hall[index_of(r, c)] = AVAILABLE` writes 79 (`'O'`) into the
  current seat. This is the Python form of `hall[r][c] = 'O';`.

After this function, every seat is free.

---

### 5.4 `display_seats` (lines 49–67)

This function prints the grid. It does three jobs: print the column header,
print each row, then print the legend.

```python
print("\n       COLUMNS")
print("      ", end="")
for c in range(COLS):
    print(f"{c + 1:3d}", end="")
print()
```

- **Line 54** prints a blank line (`\n`) followed by the word `COLUMNS`.
- **Line 55** prints six spaces to line the numbers up with the row labels.
  `end=""` tells `print` **not** to add a newline at the end, so the next
  `print` continues on the same line.
- **Line 56** loops over column numbers `0…5`.
- **Line 57** prints each column number **plus one** (so the user sees
  `1…6` instead of `0…5`). `{c + 1:3d}` is an f-string format: `3d` means
  "integer, right-aligned in a width of 3 characters". `end=""` keeps all six
  numbers on one line. In C this was `printf("%3d", c + 1);`.
- **Line 58** `print()` with nothing inside prints a single newline, ending
  the header line.

```python
print("\nROWS")
for r in range(ROWS):
    print(f"Row {r + 1}:  ", end="")
    for c in range(COLS):
        print(f"  {chr(hall[index_of(r, c)])} ", end="")
    print()
```

- **Line 61** loops over the 5 rows.
- **Line 62** prints the row label, e.g. `Row 3:  `, without a newline.
- **Line 63** loops over the 6 seats in the current row.
- **Line 64** reads the seat byte, converts it to a letter with `chr(...)`,
  and prints it surrounded by spaces. `chr(79)` gives `"O"`, `chr(88)` gives
  `"X"`. This is why the underlying storage can stay numeric.
- **Line 65** `print()` ends the row and moves to the next line.
- **Line 67** prints the legend so the reader knows what `O` and `X` mean.

Result:

```
       COLUMNS
        1  2  3  4  5  6

ROWS
Row 1:    O   O   O   O   O   O
Row 2:    O   O   O   O   O   O
...
Legend: O = Available, X = Booked
```

---

### 5.5 `is_valid_seat` (lines 70–75)

```python
def is_valid_seat(row, col):
    return 0 <= row < ROWS and 0 <= col < COLS
```

- **Line 75** checks both limits. `0 <= row < ROWS` means "row is at least 0
  **and** less than 5". `and` requires both the row and the column to pass.
  The function returns `True` or `False`.

The C version returned `1` or `0`; Python's `True`/`False` work directly in
an `if` statement, so no conversion is needed.

Why this matters: the user types 1-based numbers. If someone types row `0`,
the converted index becomes `-1`, and Python would silently use the *last*
byte of the array instead of rejecting it. This function prevents that bug.
(Removing an item with a negative index is valid Python, which is exactly why
an explicit range check is important.)

---

### 5.6 `read_int` (lines 78–91)

```python
def read_int(prompt):
    text = input(prompt).strip()
    try:
        return int(text)
    except ValueError:
        return None
```

- **Line 86** defines a helper used by every menu prompt.
- **Line 87** `input(prompt)` shows the prompt, waits for the user to press
  Enter, and returns the typed text (without the newline). `.strip()` removes
  spaces before and after, so `" 3 "` becomes `"3"`. Compare with C's
  `scanf("%d", ...)`, which reads a number directly.
- **Lines 88–91** are a `try`/`except` block. `int(text)` tries to convert the
  text to a whole number. If the text is not a valid integer (for example
  `"abc"`, `"2.5"`, or an empty line), Python raises a `ValueError` instead
  of crashing. The `except ValueError:` branch catches that error and returns
  `None`.
- `None` is Python's "no value" marker. It replaces C's special `'\0'` return
  and also replaces the need for a separate `clear_input()` function: a bad
  line is consumed completely by `input()`.

Using one helper means the menu, booking, and search all handle bad input in
exactly the same way.

---

### 5.7 `linear_search_seat` (lines 94–114)

```python
def linear_search_seat(hall, row, col):
    steps = 0

    for r in range(ROWS):
        for c in range(COLS):
            steps += 1

            if r == row and c == col:
                return chr(hall[index_of(r, c)]), steps

    return None, steps
```

This is the **linear search**. It does not jump straight to the seat; it walks
through the hall in reading order and stops when it reaches the requested
position.

- **Line 103** declares the function. It receives the hall and the target
  position.
- **Line 104** `steps = 0` starts a counter. In C this was an `int *steps`
  pointer so the caller could read the count. In Python we simply return the
  count together with the result.
- **Lines 106–107** the nested loops visit seat `(0,0)`, `(0,1)`, … `(4,5)`.
  This is the "one by one" part of linear search.
- **Line 108** `steps += 1` counts one more seat as checked. `+=` means
  "add to the existing value".
- **Line 110** compares the current row and column with the target.
- **Line 112** when they match, the function returns **two values**:
  `chr(...)` (the letter `"O"` or `"X"`) and `steps`. Python packs them into a
  tuple, and the caller unpacks them with `status, steps = ...`.
- **Line 114** if the loops finish without a match, the function returns
  `(None, steps)`. `None` plays the role of C's `'\0'` ("not found").

The result is never wrong. The only question is *how much work* it did, and
that is what `steps` reports.

---

### 5.8 `print_seat_address` (lines 117–140)

```python
def print_seat_address(hall, row, col):
    base = ctypes.addressof(ctypes.c_char.from_buffer(hall))
    calculated = base + index_of(row, col)
    direct = ctypes.addressof(ctypes.c_char.from_buffer(hall, index_of(row, col)))

    print(f"Address of hall[{row}][{col}]        : 0x{direct:x}")
    print(f"Address using pointer arithmetic : 0x{calculated:x}")
```

This is the address-calculation demonstration.

- **Line 131** finds the address of the very first byte, `hall[0][0]`:
  - `ctypes.c_char.from_buffer(hall)` creates a 1-byte C view over the start
    of the bytearray.
  - `ctypes.addressof(...)` asks Python for that view's real memory address.
  - `base` therefore holds the "base address" from the C comment.
- **Line 134** performs the pointer arithmetic:
  `calculated = base + index_of(row, col)`.
  Because a `char` is exactly **1 byte**, adding `index` moves forward
  `index` bytes. This is identical to `base + row * COLS + col` in C, since
  `sizeof(char) == 1`.
- **Line 137** finds the *real* address of the requested seat by creating a
  view that starts `index_of(row, col)` bytes into the buffer. This is the
  Python equivalent of `&hall[row][col]`.
- **Line 139** prints the real address. `0x{direct:x}` formats the number in
  hexadecimal with a `0x` prefix, like C's `%p`.
- **Line 140** prints the address obtained with the formula.

If the program is correct, both lines show the **same** address. That is the
proof that a 2D array is laid out row by row and that the formula works.

> Addresses look like `0x2590d39eeb8`. They change between runs because of
> **ASLR** (Address Space Layout Randomisation), a security feature of modern
> operating systems. Equal addresses within a run is the meaningful result.

---

### 5.9 `book_seat` (lines 143–185)

This function performs the booking. It is the longest function, so it is
split into three stages.

**Stage 1 — read and validate the input (lines 151–167)**

```python
user_row = read_int(f"\nEnter row number (1 to {ROWS}): ")
if user_row is None:
    print("Invalid input.")
    return

user_col = read_int(f"Enter column number (1 to {COLS}): ")
if user_col is None:
    print("Invalid input.")
    return

row = user_row - 1
col = user_col - 1

if not is_valid_seat(row, col):
    print("Sorry, that seat does not exist. Please choose another.")
    return
```

- **Line 151** asks for the row. `f"\nEnter row number (1 to {ROWS}): "` is an
  f-string: `{ROWS}` is replaced by `5`, and `\n` starts the prompt on a new
  line. The result is stored in `user_row`.
- **Lines 152–154** if `read_int` returned `None`, the user typed something
  that is not a whole number. Print a message and `return`, which leaves
  `book_seat` and goes back to the menu.
- **Line 156** does the same for the column, using `COLS` (6).
- **Lines 157–159** repeat the invalid-input check for the column.
- **Lines 162–163** convert the user's 1-based numbers to 0-based indexes.
  R1C1 becomes `(0, 0)`, R5C6 becomes `(4, 5)`.
- **Lines 165–167** `not is_valid_seat(row, col)` is true when the seat is
  outside the grid (for example R9C9 or R0C3). The message is printed and the
  function stops. Note `not` reverses the boolean.

**Stage 2 — linear search the seat (lines 169–176)**

```python
status, steps = linear_search_seat(hall, row, col)

if status is None:
    print("Seat not found by linear search.")
    return

print(f"Linear search checked {steps} seat(s) to find this position.")
```

- **Line 170** calls the search and unpacks both returned values into
  `status` and `steps`.
- **Lines 172–174** `status is None` means the search did not find the seat.
  After the range check this should never happen — it is a safety net, just
  like the `'\0'` check in the C version.
- **Line 176** reports how many seats the linear search inspected. For R1C1
  that is 1; for R5C6 it is 30.

**Stage 3 — book it or reject it (lines 178–185)**

```python
if status == "O":
    hall[index_of(row, col)] = BOOKED
    print(f"Booking successful! Seat R{user_row}C{user_col} is now booked.")
    print_seat_address(hall, row, col)
else:
    print(f"Sorry, seat R{user_row}C{user_col} is already taken. "
          "Please choose another.")
    print_seat_address(hall, row, col)
```

- **Line 178** checks whether the seat is free. `"O"` is the letter returned
  by the search.
- **Line 179** changes the stored byte from 79 (`'O'`) to 88 (`'X'`). This is
  the actual booking. Since `hall` is a `bytearray` (mutable), the change is
  permanent for the rest of the run, and `display_seats` will show `X` later.
- **Line 180** prints the confirmation with the user's original 1-based
  numbers, so the message says `R2C3` rather than `hall[1][2]`.
- **Line 181** shows the addresses for the booked seat.
- **Lines 182–185** the `else` branch handles an already-booked seat. The
  address is still printed so the user can compare it with the free case.
  Note the string spanning lines 183–184: two adjacent string literals are
  automatically joined by Python (the same trick works in C).

If you book the same seat twice, the second attempt takes the `else` branch
and changes nothing.

---

### 5.10 `search_seat` (lines 188–222)

This function is deliberately similar to `book_seat`; only the final stage
differs, because searching must **not** modify anything.

```python
user_row = read_int(f"\nEnter row number to search (1 to {ROWS}): ")
if user_row is None:
    print("Invalid input.")
    return

user_col = read_int(f"Enter column number to search (1 to {COLS}): ")
if user_col is None:
    print("Invalid input.")
    return

row = user_row - 1
col = user_col - 1

if not is_valid_seat(row, col):
    print("That seat is outside the hall. Please try again.")
    return
```

- **Lines 193–201** read and validate both numbers exactly like `book_seat`.
  The only difference is the wording of the prompts, which includes the word
  "search" so the user knows which action is running.
- **Lines 203–204** convert to 0-based indexes.
- **Lines 206–208** reject positions outside the hall with the search-specific
  message.

```python
status, steps = linear_search_seat(hall, row, col)

if status is not None:
    print(f"Linear search checked {steps} seat(s) to find this position.")

    if status == "O":
        print(f"Seat R{user_row}C{user_col} is AVAILABLE ('O').")
    else:
        print(f"Seat R{user_row}C{user_col} is BOOKED ('X').")

    print_seat_address(hall, row, col)
else:
    print("Seat was not found.")
```

- **Line 210** runs the same linear search used by booking.
- **Line 212** `status is not None` means the seat was found. This check is
  the opposite of the one in `book_seat`.
- **Line 213** reports the number of seats checked.
- **Lines 215–218** choose the correct message. `"O"` means available;
  anything else (which can only be `"X"` here) means booked.
- **Line 220** prints the two addresses so the search result is backed by the
  same address demonstration.
- **Lines 221–222** handle the impossible "not found" case defensively.

Searching never writes to `hall`, so you can search the same seat any number
of times without changing it.

---

### 5.11 `main` and program start (lines 225–263)

```python
def main():
    hall = bytearray(ROWS * COLS)

    initialize_seats(hall)

    while True:
        print("\n===== CINEMA HALL BOOKING SYSTEM =====")
        print("1. Display seats")
        print("2. Book a seat")
        print("3. Search a seat (Linear Search)")
        print("4. Exit")

        choice = read_int("Enter your choice: ")

        if choice is None:
            print("Invalid input. Please enter a number.")
            continue

        if choice == 1:
            display_seats(hall)
        elif choice == 2:
            book_seat(hall)
        elif choice == 3:
            search_seat(hall)
        elif choice == 4:
            print("Thank you for using the booking system.")
            return
        else:
            print("Wrong choice. Please enter 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
```

- **Line 228** defines `main`, which holds the program's overall flow. C's
  `int main(void)` returns an integer; Python's `main` simply returns when it
  is finished.
- **Line 231** creates the hall: `bytearray(5 * 6)` makes 30 bytes, all
  initially `0`. C's `char hall[ROWS][COLS];` reserves the same 30 bytes on
  the stack.
- **Line 233** fills all 30 bytes with `'O'` (79).
- **Line 235** `while True:` is an infinite loop, the Python form of C's
  `while (1)`. It only ends when a `return` or `break` runs.
- **Lines 236–240** print the menu. The leading `\n` puts a blank line
  between the previous output and the menu, keeping the screen tidy.
- **Line 242** reads the menu choice with the shared helper.
- **Lines 245–247** if the input was not a number, warn the user and
  `continue`, which jumps back to the top of the loop and prints the menu
  again. This replaces C's `clearInput(); continue;`.
- **Lines 249–250** choice `1` shows the seats.
- **Lines 251–252** choice `2` books a seat.
- **Lines 253–254** choice `3` searches a seat.
- **Lines 255–257** choice `4` thanks the user and `return`s from `main`,
  ending the program.
- **Lines 258–259** any other number prints a warning; the loop then repeats.
- **Lines 262–263**:

  ```python
  if __name__ == "__main__":
      main()
  ```

  Every Python file has a built-in variable called `__name__`. When the file
  is run directly, `__name__` equals `"__main__"` and `main()` is called. If
  the file were imported by another program, `main()` would **not** run. This
  is the standard Python way of marking the starting point and replaces
  C's `int main(void)` entry point.

---

## 6. How linear search counts its steps

The search always starts at R1C1 and moves left to right, top to bottom. The
number of seats checked is simply the flat index **plus one**:

| Seat requested (1-based) | Internal (row, col) | Flat index `r*6+c` | Seats checked (`steps`) |
|--------------------------|---------------------|--------------------|--------------------------|
| R1C1 | (0, 0) | 0 | 1 |
| R1C6 | (0, 5) | 5 | 6 |
| R2C1 | (1, 0) | 6 | 7 |
| R2C3 | (1, 2) | 8 | 9 |
| R4C4 | (3, 3) | 21 | 22 |
| R5C6 | (4, 5) | 29 | 30 |

This shows the cost of linear search:

- **Best case:** the first seat — 1 check.
- **Worst case:** the last seat — 30 checks.
- **Average case:** about 15 checks.

For a 5 × 6 hall this is trivial. For a million seats, linear search becomes
slow, which is why real systems use hash tables or indexes. The program uses
linear search because it is the concept being demonstrated.

---

## 7. How the address calculation works

Suppose the hall starts at some base address, for example `0x1000` (a made-up
number for illustration). Every byte is one seat.

| Seat | `row * COLS + col` | Calculated address |
|------|--------------------|--------------------|
| `hall[0][0]` | `0*6+0 = 0` | `0x1000 + 0 = 0x1000` |
| `hall[0][5]` | `0*6+5 = 5` | `0x1000 + 5 = 0x1005` |
| `hall[1][0]` | `1*6+0 = 6` | `0x1000 + 6 = 0x1006` |
| `hall[1][2]` | `1*6+2 = 8` | `0x1000 + 8 = 0x1008` |
| `hall[4][5]` | `4*6+5 = 29` | `0x1000 + 29 = 0x101D` |

`0x101D` is `0x1000 + 29` written in hexadecimal. The key observations:

1. Moving **one column right** adds **1 byte**.
2. Moving **one row down** adds **6 bytes** (one whole row, because
   `COLS = 6`).
3. Therefore the general formula is `base + row * COLS + col`.
4. The program's `calculated` address always matches the `direct` address,
   proving that the formula describes the real layout.

In C you would write:

```c
char *calculated = &hall[0][0] + row * COLS + col;
```

In Python the same idea is:

```python
calculated = base + index_of(row, col)
```

The difference is only syntax; pointer arithmetic on a `char *` also moves one
byte at a time.

---

## 8. Sample run

Below is a real session (addresses shortened for readability). User input is
shown in **bold**.

```
===== CINEMA HALL BOOKING SYSTEM =====
1. Display seats
2. Book a seat
3. Search a seat (Linear Search)
4. Exit
Enter your choice: 1

       COLUMNS
        1  2  3  4  5  6

ROWS
Row 1:    O   O   O   O   O   O
Row 2:    O   O   O   O   O   O
Row 3:    O   O   O   O   O   O
Row 4:    O   O   O   O   O   O
Row 5:    O   O   O   O   O   O

Legend: O = Available, X = Booked

===== CINEMA HALL BOOKING SYSTEM =====
...
Enter your choice: 2

Enter row number (1 to 5): 2
Enter column number (1 to 6): 3
Linear search checked 9 seat(s) to find this position.
Booking successful! Seat R2C3 is now booked.
Address of hall[1][2]        : 0x2590d39eeb8
Address using pointer arithmetic : 0x2590d39eeb8

===== CINEMA HALL BOOKING SYSTEM =====
...
Enter your choice: 3

Enter row number to search (1 to 5): 2
Enter column number to search (1 to 6): 3
Linear search checked 9 seat(s) to find this position.
Seat R2C3 is BOOKED ('X').
Address of hall[1][2]        : 0x2590d39eeb8
Address using pointer arithmetic : 0x2590d39eeb8

===== CINEMA HALL BOOKING SYSTEM =====
...
Enter your choice: 4
Thank you for using the booking system.
```

Things to notice:

- R2C3 needs **9** checks because it is the 9th seat in reading order.
- Both address lines are identical.
- After booking, searching the same seat reports `BOOKED ('X')`.
- Running the program again starts with a fresh, all-`O` hall; bookings are
  not saved to a file.

---

## 9. Error handling and edge cases

| Situation | Input | What the program does |
|-----------|-------|-----------------------|
| Menu choice is a word | `abc` | "Invalid input. Please enter a number." and shows the menu again. |
| Menu choice is a decimal | `2.5` | Treated as invalid, because `int("2.5")` fails. |
| Empty line | (just Enter) | Treated as invalid; no crash. |
| Row is text during booking | `abc` | "Invalid input." and returns to the menu. |
| Row is out of range | `9` | "Sorry, that seat does not exist..." |
| Row is `0` | `0` | Rejected by `is_valid_seat`; never uses a negative index. |
| Seat already booked | booking R2C3 twice | "Sorry, seat R2C3 is already taken..." — the map does not change. |
| Column out of range while searching | `9` | "That seat is outside the hall. Please try again." |

Checked with Python 3.14 on Windows. The same logic works on macOS and Linux.

---

## 10. C vs Python: what changed and why

| C code | Python code | Reason |
|--------|-------------|--------|
| `#include <stdio.h>` | nothing needed | `print` and `input` are built into Python. |
| `#define ROWS 5` | `ROWS = 5` | Python constants are ordinary variables by convention. |
| `char hall[ROWS][COLS];` | `hall = bytearray(ROWS * COLS)` | Python has no fixed-size C arrays; `bytearray` gives a contiguous block. |
| `hall[r][c]` | `hall[r * COLS + c]` | We store the grid flat so the memory layout matches C exactly. |
| `printf("...")` | `print(f"...")` | f-strings insert values directly, easier than `%d`. |
| `scanf("%d", &x)` | `int(input(...))` | Reads a whole line, then converts it. |
| `clearInput()` | not needed | `input()` already consumes the entire line. |
| `return '\0';` | `return None` | `None` is Python's "nothing found" value. |
| `int *steps` output parameter | return `(status, steps)` | Python functions can return several values at once. |
| `&hall[r][c]` | `ctypes.addressof(ctypes.c_char.from_buffer(...))` | Python hides raw pointers; `ctypes` exposes them when needed. |
| `switch (choice)` | `if / elif / else` | Python has no `switch` statement. |
| `while (1)` | `while True` | Same infinite loop, Python spelling. |
| Function prototypes | not needed | Python reads the whole file before running; functions may be defined in any order. |
| `malloc`/pointers | not needed | The `bytearray` owns its memory and grows/shrinks safely. |

**What stayed the same**

- The row-major formula `row * COLS + col`.
- The linear search order and the meaning of `steps`.
- The address formula `base + row * COLS + col`.
- The menu, messages, seat symbols, and the 5 × 6 size.
- The behaviour that booking changes `O` to `X` and searching does not change
  anything.

**Key Python detail:** `bytearray` is *mutable* and is passed to functions by
reference. When `book_seat` writes `hall[index] = BOOKED`, `main` sees the
change immediately. If the hall were a `bytes` object (immutable) or an
integer, the change would be lost. This is the closest Python equivalent of
C's array-decays-to-pointer behaviour.

---

## 11. Practice ideas

If you want to extend the program after understanding it:

1. **Cancel a booking** — change `X` back to `O` after asking for the seat.
2. **Count free seats** — loop over all 30 bytes and count `'O'`.
3. **Show only booked seats** — a small report of every `X`.
4. **Multiple halls** — use a list of `bytearray`s and ask which hall to use.
5. **Persist bookings** — save the 30 characters to a text file when exiting
   and load them at startup.
6. **Bigger grid** — change `ROWS`/`COLS` and confirm that everything,
   including the address calculation, still works.
7. **Binary search comparison** — a 2D grid is not sorted by seat status, so
   explain in writing why binary search does not apply here.

Each of these reinforces the three original concepts without changing the
overall structure.

---

*This README describes `cinema_booking.py`, the Python conversion of
`cinema.c`. Line numbers match the shipped file.*
