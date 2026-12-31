"""Chest armour in the spare bays around the intake stock and on the chest skids."""
def numbers(row):
    return [None if f == "-" else "CH-" + f for f in row.split()]


FLOOR = numbers("995-R 995-L 901 902-A 902-B 902-C 903 905 906-H 908-R 908-L 909-R 909-L 910-R 910-L 911-R 911-L 912-R 912-L 913-R 913-L 914-R 914-L 917-R 917-L 919-A 919-B 919-C 919-D 919-E 922 929 930-R 930-L 931-R 931-L 932-A 933-A 933-D")
# Too tall for the hook's 2.75 m stop, or too long for the trolley.
FLOWN = numbers("901 903 905 917-R 917-L 922 932-A")

# Thin dimension across each slot, longest upright.
BACKS = numbers("935 945-B 945-C 942-R 942-L 939-R 939-L 940-R 940-L 941-R 941-L")
BELLY = numbers("938 944 967 973-B 951-A 951-B 951-C 977-A 978-C 978-A 978-B 975-R 975-L")
FLOOR += BACKS + BELLY
STRIPS = numbers("936-B 945-A 915-R 915-L 916-R 916-L 902-D 933-C 959-R 959-L 963 977-C 928 919-H")
FLOOR += STRIPS
