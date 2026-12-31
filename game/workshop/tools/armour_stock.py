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
