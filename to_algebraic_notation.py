

# Convert the list indices to the correct Algebraic Chess Notation position.
def to_algebraic_notation(row, col):

    # For column, we will add the column index to the ASCII value of a
    letter = chr(ord('a') + col)

    # For row, we just need to add one to get the correct chess row number.
    number = row + 1

    # Combine the column letter and the row number for the notation.
    return letter + str(number)


def from_algebraic_notation(notation):

    # Take the letter from the string to convert it back to the column number.
    letter = notation[0]
    col = ord(letter) - ord('a')

    # Take the number from the string to convert it back to the row number.
    number = notation[1]
    row = int(number) - 1

    return [row, col]