"""Chest armour in the spare bays around the intake stock and on the chest skids."""
def numbers(row):
    return [None if f == "-" else "CH-" + f for f in row.split()]


LONG = [("R", numbers("921 925 923 924 928")), ("R", numbers("927 919-H 932-B 992-R 992-L"))]
ENDS = [("f", numbers("915-R 915-L 904 - -")), ("f", numbers("916-R 916-L 918-C 918-D 902-D"))]
CORNERS = [("k", numbers("993-R 993-L 994-R 994-L 926 907")), ("f", numbers("933-C - 906-E - -"))]
SMALL = numbers("906-A 906-B 906-C 906-D 906-F 906-G 906-J 907-S 918-A 918-E 919-F 919-J 919-K 927-B 934-A 934-B 195 199-A 199-B 199-C")
SMALL += "H-12080 D-16060 H-10060 D-16080 D-30150 H-10090 H-12150 H-16030 H-16150".split()
MEDIUM = numbers("918-B 920-R 920-L")
FLOOR = numbers("995-R 995-L 901 902-A 902-B 902-C 903 905 906-H 908-R 908-L 909-R 909-L 910-R 910-L 911-R 911-L 912-R 912-L 913-R 913-L 914-R 914-L 917-R 917-L 919-A 919-B 919-C 919-D 919-E 922 929 930-R 930-L 931-R 931-L 932-A 933-A 933-D")
# Too tall for the hook's 2.75 m stop, or too long for the trolley.
FLOWN = numbers("901 903 905 917-R 917-L 922 932-A")

# Back and belly hardware continues into the free drawers behind the front.
SMALL += numbers("943 946 947 948 954 955 956 957-R 957-L 958 961 962 964-R 964-L 965 966 969 970-A 970-B 970-C 970-D 970-E 972 973-A 973-C 973-D 973-E 974-B 976-R 976-L 977-E 977-F 977-G 977-H 978-E 978-G 979-B")
SMALL += "D-04030 D-06025 D-08045 H-06010 H-06035 H-10080 H-12120 R-14".split()
MEDIUM += numbers("952-R 952-L 953 971-R 971-L 974-A 996-R 996-L 997-R 997-L 998-R 998-L 977-B")
SLOTS = numbers("937-A-R 937-A-L 960-R 960-L 978-F 978-D")
TALL = numbers("936-A 936-B 937-B 937-C 937-D 945-A 959-R 959-L 963 977-C")
# Thin dimension across each slot, longest upright.
BACKS = numbers("935 945-B 945-C 942-R 942-L 939-R 939-L 940-R 940-L 941-R 941-L")
BELLY = numbers("938 944 967 973-B 951-A 951-B 951-C 977-A 978-C 978-A 978-B 975-R 975-L")
FLOOR += BACKS + BELLY
RESERVED = set(SMALL + MEDIUM + SLOTS + TALL + FLOOR + ["CH-938"])
