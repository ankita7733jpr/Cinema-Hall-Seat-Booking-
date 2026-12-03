"""
============================================================
Cinema Hall Seat Booking System
Concepts used:
1. 2D array (stored row by row in one flat block of memory)
2. Linear search
3. Address calculation using pointer arithmetic
============================================================

In C the hall is declared as:  char hall[ROWS][COLS];
A 2D array in C is really one continuous block of bytes laid out
row by row. Python's bytearray gives us the same continuous block,
so the address arithmetic behaves exactly like the C version.
"""

import ctypes

# The hall has 5 rows and 6 columns, so 30 seats in total.
ROWS = 5
COLS = 6

# Seats are stored as single bytes (ASCII codes), just like C's char.
# ord("O") == 79 and ord("X") == 88.
AVAILABLE = ord("O")   # 'O' means the seat is free
BOOKED = ord("X")      # 'X' means the seat is already booked


# ------------------------------------------------------------
# Convert a (row, column) pair into a single flat index.
#
# C stores a 2D array in row-major order:
#     index = row * COLS + column
#
# Example: row 2, column 3  ->  2 * 6 + 3 = 15
# ------------------------------------------------------------
def index_of(row, col):
    return row * COLS + col


# ------------------------------------------------------------
# Fill every seat with 'O' (available).
# ------------------------------------------------------------
def initialize_seats(hall):
    for r in range(ROWS):
        for c in range(COLS):
            hall[index_of(r, c)] = AVAILABLE


# ------------------------------------------------------------
# Display the 2D seat grid.
# Rows and columns are shown starting from 1 for the user.
# ------------------------------------------------------------
def display_seats(hall):
    print("\n       COLUMNS")
    print("      ", end="")
    for c in range(COLS):
        print(f"{c + 1:3d}", end="")
    print()

    print("\nROWS")
    for r in range(ROWS):
        print(f"Row {r + 1}:  ", end="")
        for c in range(COLS):
            print(f"  {chr(hall[index_of(r, c)])} ", end="")
        print()

    print("\nLegend: O = Available, X = Booked")


# ------------------------------------------------------------
# Check that row and column are inside the array.
# The user enters 1-based numbers, arrays use 0-based indexes.
# ------------------------------------------------------------
def is_valid_seat(row, col):
    return 0 <= row < ROWS and 0 <= col < COLS


# ------------------------------------------------------------
# Read a whole line from the keyboard and try to convert it to int.
# Returns the number, or None when the text is not a valid integer.
#
# In C this needed scanf() plus clear_input() to remove the bad
# characters. Python's input() always reads the whole line, so a
# failed conversion simply returns None and no garbage is left over.
# ------------------------------------------------------------
def read_int(prompt):
    text = input(prompt).strip()
    try:
        return int(text)
    except ValueError:
        return None


# ------------------------------------------------------------
# LINEAR SEARCH:
# We visit seats one by one from hall[0][0] to hall[ROWS-1][COLS-1]
# until we reach the seat the user asked for.
#
# The variable steps counts how many seats were checked.
# Returns (status, steps), where status is "O" or "X" if the seat
# was found, or None if it was not found.
# ------------------------------------------------------------
def linear_search_seat(hall, row, col):
    steps = 0

    for r in range(ROWS):
        for c in range(COLS):
            steps += 1

            if r == row and c == col:
                # Seat found: return its current status ("O" or "X")
                return chr(hall[index_of(r, c)]), steps

    return None, steps   # seat not found


# ------------------------------------------------------------
# ADDRESS CALCULATION USING POINTER ARITHMETIC:
#
# A 2D array is stored in memory row by row.
# hall[0][0] is the first byte.
# The address of hall[row][col] is:
#
#     base address + row * COLS + col
#
# We print both this calculated address and the real address of
# the element, so we can see that they are the same.
# ------------------------------------------------------------
def print_seat_address(hall, row, col):
    # Address of the very first byte, hall[0][0].
    base = ctypes.addressof(ctypes.c_char.from_buffer(hall))

    # "Pointer arithmetic": move forward by the flat index.
    calculated = base + index_of(row, col)

    # Real address of that exact byte in the bytearray.
    direct = ctypes.addressof(ctypes.c_char.from_buffer(hall, index_of(row, col)))

    print(f"Address of hall[{row}][{col}]        : 0x{direct:x}")
    print(f"Address using pointer arithmetic : 0x{calculated:x}")


# ------------------------------------------------------------
# Book a seat:
# 1. Read row and column from the user.
# 2. Convert to 0-based indexes.
# 3. Use linear search to confirm the position.
# 4. Change 'O' to 'X' if it is free.
# ------------------------------------------------------------
def book_seat(hall):
    user_row = read_int(f"\nEnter row number (1 to {ROWS}): ")
    if user_row is None:
        print("Invalid input.")
        return

    user_col = read_int(f"Enter column number (1 to {COLS}): ")
    if user_col is None:
        print("Invalid input.")
        return

    # Convert user numbers (1-based) to array indexes (0-based)
    row = user_row - 1
    col = user_col - 1

    if not is_valid_seat(row, col):
        print("Sorry, that seat does not exist. Please choose another.")
        return

    # Linear search finds the seat and returns its status ("O" or "X")
    status, steps = linear_search_seat(hall, row, col)

    if status is None:
        print("Seat not found by linear search.")
        return

    print(f"Linear search checked {steps} seat(s) to find this position.")

    if status == "O":
        hall[index_of(row, col)] = BOOKED
        print(f"Booking successful! Seat R{user_row}C{user_col} is now booked.")
        print_seat_address(hall, row, col)
    else:
        print(f"Sorry, seat R{user_row}C{user_col} is already taken. "
              "Please choose another.")
        print_seat_address(hall, row, col)


# ------------------------------------------------------------
# Search a seat:
# Use linear search to locate the position, then read the value.
# ------------------------------------------------------------
def search_seat(hall):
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


# ------------------------------------------------------------
# Program entry point: show the menu until the user chooses Exit.
# ------------------------------------------------------------
def main():
    # 5 x 6 = 30 bytes of continuous memory, exactly like
    # C's char hall[ROWS][COLS].
    hall = bytearray(ROWS * COLS)

    initialize_seats(hall)

    while True:
        print("\n===== CINEMA HALL BOOKING SYSTEM =====")
        print("1. Display seats")
        print("2. Book a seat")
        print("3. Search a seat (Linear Search)")
        print("4. Exit")

        choice = read_int("Enter your choice: ")

        # Check that the user typed a number.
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


main()
