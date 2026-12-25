"""W1c. Run with python3 plan.py. All lengths in metres. No sibling checkout needed."""
import csv
import json
import math
import runpy
import sys
from pathlib import Path
from html import escape
from collections import Counter, defaultdict
from itertools import combinations, permutations
from math import ceil, hypot

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
layout = json.loads((ROOT/'game/workshop/assets/workshop-layout.json').read_text())
W = layout['workshop']
H = W['parts_hall']
# Import data and geometry only. The old command line defaults also write old drawings.
F6 = runpy.run_path(str(HERE.parent/'handoff/swarm/F6-storage.py'))
F3, Z, units = (F6[k] for k in ('f3','zones','UNITS'))
failures = []
def test(label, ok, detail):
    print('PASS' if ok else 'FAIL', label, detail)
    if not ok:
        failures.append(label)


# M3, counts for both sides. Sizes are maxima over each sorted axis.
CHEST = """\
CH-101 2 1500x340x100 base crane
CH-102 2 1560x360x100 base crane
CH-103 4 260x160x150 base hand
CH-104 1 940x180x100 base crane
CH-105 2 840x630x30 base crane
CH-106 2 1170x180x80 base crane
CH-107 2 1160x560x80 base crane
CH-108 4 160x30x30 base pocket
CH-110 4 248x220x160 base two-hand
CH-111 4 950x220x160 base two-hand
CH-112 4 185x35x20 base pocket
CH-113 4 260x250x220 base two-hand
CH-114 4 330x100x80 base hand
CH-115 4 220x100x60 base hand
CH-116 4 1490x120x100 base two-hand
CH-117 6 210x58x40 base pocket
CH-118 8 700x200x50 base two-hand
CH-119 2 160x150x90 base hand
CH-120 4 870x110x110 base crane
CH-121 2 1595x70x50 base two-hand
CH-122 2 1335x70x50 base two-hand
CH-123 2 295x70x50 base hand
CH-124 2 130x50x10 base pocket
CH-125 2 1280x218x50 base two-hand
CH-126 2 1190x120x45 base two-hand
CH-127 1 1140x530x40 base crane
CH-128 1 1120x70x50 base two-hand
CH-129 3 1120x427x20 base two-hand
CH-130 2 1030x36x36 base two-hand
CH-131 4 390x280x240 base crane
CH-132 2 600x280x240 base crane
CH-133 2 535x453x50 base two-hand
CH-134 1 1440x540x20 base crane
CH-135 2 1180x150x60 base two-hand
CH-136 2 930x320x40 base crane
CH-137 2 920x580x40 base crane
CH-138 2 1490x260x20 base two-hand
CH-139 4 820x28x14 base pocket
CH-140 4 128x128x30 base pocket
CH-151 4 160x160x130 dock hand
CH-152 2 1104x517x64 dock crane
CH-153 2 1104x504x64 dock two-hand
CH-154 4 1600x24x24 dock two-hand
CH-155 4 940x40x40 dock hand
CH-156 4 400x40x40 dock hand
CH-157 2 847x235x90 dock two-hand
CH-158 2 847x186x84 dock two-hand
CH-159 4 85x38x38 dock pocket
CH-160 8 24x24x18 dock pocket
CH-161 4 458x68x13 dock pocket
CH-162 6 78x78x60 dock pocket
CH-163 1 1650x81x81 dock two-hand
CH-164 1 1650x95x95 dock two-hand
CH-165 2 1650x21x21 dock hand
CH-166 2 1650x28x28 dock hand
CH-167 1 1650x36x36 dock hand
CH-168 1 1650x51x51 dock hand
CH-169 2 38x38x4 dock pocket
CH-170 4 325x325x110 dock hand
CH-171 1 380x380x125 dock hand
CH-172 1 213x207x19 dock pocket
CH-173 1 210x210x110 dock pocket
CH-174 1 186x186x25 dock pocket
CH-175 1 155x155x79 dock pocket
CH-176 1 270x270x41 dock pocket
CH-177 4 70x18x18 dock pocket
CH-178 4 41x18x18 dock pocket
CH-179 1 122x96x74 dock pocket
CH-180 1 122x96x74 dock pocket
CH-181 2 161x78x10 dock pocket
CH-182 2 203x22x6 dock pocket
CH-183 1 470x285x82 dock hand
CH-184 3 111x75x68 dock pocket
CH-185 1 310x30x7 dock pocket
CH-186 1 260x41x33 dock pocket
CH-187 1 342x193x6 dock pocket
CH-188 1 370x225x4 dock hand
CH-189 1 136x24x24 dock pocket
CH-190 2 694x662x315 dock hand
CH-191 2 1568x1505x932 dock hand
CH-192 2 1698x1404x802 dock hand
CH-193 2 2754x1620x1302 dock hand
CH-193-B 4 84x80x26 dock pocket
CH-193-C 4 60x30x5 dock pocket
CH-193-D 2 71x38x38 dock pocket
CH-193-E 2 28x28x20 dock pocket
CH-193-F 1 1722x834x451 dock hand
CH-194 1 3172x1649x888 dock hand
CH-195 24 43x33x28 dock,front pocket
CH-196 4 110x28x24 dock pocket
CH-197 2 314x140x140 dock hand
CH-198 2 99x99x75 dock pocket
CH-198-A 2 148x89x62 dock pocket
CH-198-B 4 28x28x8 dock pocket
CH-198-C 2 44x44x42 dock pocket
CH-198-D 2 147x31x23 dock pocket
CH-198-E 2 180x64x64 dock pocket
CH-199 1 214x50x27 dock pocket
CH-199-A 24 46x28x28 dock,front pocket
CH-199-B 24 38x22x22 dock,front pocket
CH-199-C 24 28x28x16 dock,front pocket
CH-201 4 670x457x220 skeleton two-hand
CH-202 2 1320x280x230 skeleton two-hand
CH-203 4 470x399x220 skeleton two-hand
CH-204 4 550x328x220 skeleton two-hand
CH-205 2 1020x260x220 skeleton crane
CH-206 2 1020x260x220 skeleton two-hand
CH-207 2 210x210x170 skeleton hand
CH-211 1 500x360x230 skeleton two-hand
CH-212 2 1230x280x120 skeleton two-hand
CH-213 2 450x230x30 skeleton hand
CH-214 1 450x280x230 skeleton hand
CH-221 1 3060x440x410 skeleton crane
CH-222 2 440x380x320 skeleton two-hand
CH-223 4 380x380x30 skeleton hand
CH-224 1 900x280x80 skeleton two-hand
CH-225 2 230x47x28 skeleton hand
CH-226 2 260x260x190 skeleton hand
CH-227 2 1700x440x40 skeleton two-hand
CH-231 2 1950x295x240 skeleton crane
CH-232 6 190x140x85 skeleton hand
CH-233 2 1950x240x25 skeleton two-hand
CH-234 4 200x40x20 skeleton hand
CH-235 2 260x240x100 skeleton hand
CH-236 2 450x240x100 skeleton hand
CH-241-L 1 1930x260x110 skeleton crane
CH-241-R 1 1930x260x110 skeleton crane
CH-242 4 270x180x80 skeleton hand
CH-243 4 600x180x140 skeleton two-hand
CH-244 2 1435x210x25 skeleton two-hand
CH-251 2 1730x160x160 skeleton two-hand
CH-252 2 203x170x160 skeleton hand
CH-261 4 730x160x160 skeleton two-hand
CH-262 4 55x48x29 skeleton pocket
CH-271 4 470x220x179 skeleton hand
CH-272 2 1230x260x25 skeleton two-hand
CH-273 2 1070x280x20 skeleton hand
CH-281 2 1259x353x70 skeleton hand
CH-282 2 1262x353x70 skeleton hand
CH-283 2 239x116x70 skeleton hand
CH-284 2 59x48x38 skeleton pocket
CH-301 4 160x160x30 mounts hand
CH-302 12 80x80x9 mounts pocket
CH-303 4 85x85x28 mounts pocket
CH-304 4 146x124x52 mounts hand
CH-305 4 46x40x40 mounts hand
CH-306 4 7x6x6 mounts pocket
CH-307 4 7x7x7 mounts pocket
CH-308 4 162x82x9 mounts hand
CH-309 8 30x26x11 mounts pocket
CH-310 4 24x22x9 mounts pocket
CH-311 8 26x8x8 mounts pocket
CH-312 4 116x30x10 mounts pocket
CH-313 4 70x60x20 mounts hand
CH-314 4 156x124x10 mounts hand
CH-351 2 1380x440x24 neck two-hand
CH-352 2 880x440x24 neck two-hand
CH-353 1 476x436x40 neck two-hand
CH-354 1 1380x910x25 neck two-hand
CH-355 1 880x880x60 neck two-hand
CH-356 1 665x440x440 neck crane
CH-357 1 40x30x30 neck pocket
CH-358 1 390x390x35 neck hand
CH-361 1 960x300x40 neck two-hand
CH-362 1 960x40x40 neck hand
CH-363 1 1105x910x25 neck two-hand
CH-364 1 910x490x25 neck two-hand
CH-365 1 910x440x25 neck two-hand
CH-366 1 390x100x21 neck hand
CH-367 2 1430x680x25 neck two-hand
CH-371 1 424x401x34 neck hand
CH-372 1 124x124x25 neck pocket
CH-373 1 360x320x10 neck hand
CH-374 1 70x55x40 neck pocket
CH-375 1 160x80x60 neck hand
CH-401 2 250x228x34 wheels two-hand
CH-402 4 42x42x12 wheels pocket
CH-403 2 27x27x3 wheels pocket
CH-404 8 24x24x6 wheels pocket
CH-405 4 18x18x18 wheels pocket
CH-406 2 42x42x4 wheels pocket
CH-407 2 132x132x15 wheels hand
CH-408 2 64x33x33 wheels hand
CH-409 2 98x33x33 wheels hand
CH-410 2 136x136x14 wheels hand
CH-411 2 144x144x70 wheels hand
CH-412 2 144x144x42 wheels hand
CH-413 4 180x180x32 wheels hand
CH-414 2 22x7x6 wheels pocket
CH-415 2 103x32x32 wheels hand
CH-416 2 26x26x2 wheels pocket
CH-417 2 28x28x10 wheels pocket
CH-418 2 250x132x84 wheels hand
CH-419 4 32x32x17 wheels pocket
CH-420 2 31x27x6 wheels pocket
CH-421 2 121x87x70 wheels hand
CH-422 2 50x50x6 wheels pocket
CH-423 2 69x69x6 wheels pocket
CH-424 6 23x9x9 wheels pocket
CH-425 2 69x69x34 wheels pocket
CH-426 2 72x28x9 wheels pocket
CH-427 2 228x90x15 wheels hand
CH-428 2 154x153x13 wheels pocket
CH-431 2 31x31x10 wheels pocket
CH-432 4 47x47x12 wheels pocket
CH-433 2 47x47x4 wheels pocket
CH-434 2 108x34x34 wheels hand
CH-435 2 184x160x61 wheels hand
CH-436 2 47x47x5 wheels pocket
CH-451 2 1200x220x100 floor two-hand
CH-452 4 72x30x30 floor pocket
CH-453 1 650x300x108 floor two-hand
CH-454 1 1000x200x108 floor two-hand
CH-455 2 415x300x108 floor two-hand
CH-456 2 240x200x108 floor two-hand
CH-457 2 1146x108x100 floor two-hand
CH-458 2 1330x124x108 floor two-hand
CH-461 1 606x232x101 floor hand
CH-462 4 120x79x62 floor hand
CH-463 2 64x12x3 floor pocket
CH-464 1 290x86x9 floor pocket
CH-465 2 105x68x62 floor pocket
CH-466 2 670x266x28 floor pocket
CH-467 2 507x71x34 floor pocket
CH-468 1 112x50x14 floor pocket
CH-469 2 729x338x16 floor pocket
CH-471 1 1160x655x12 floor two-hand
CH-472 1 1160x375x12 floor two-hand
CH-473 1 1160x320x12 floor two-hand
CH-474 12 43x24x24 floor pocket
CH-475 1 398x208x7 floor pocket
CH-476 1 396x206x11 floor hand
CH-477 2 45x22x19 floor pocket
CH-478 1 75x36x15 floor pocket
CH-501 4 300x120x120 cage hand
CH-502 4 1872x110x80 cage two-hand
CH-503 4 610x95x56 cage hand
CH-504 2 1340x100x80 cage two-hand
CH-505 2 1270x94x80 cage two-hand
CH-506 1 1270x320x94 cage two-hand
CH-507 2 1490x120x45 cage two-hand
CH-508 2 1510x185x80 cage two-hand
CH-509 1 1196x249x45 cage two-hand
CH-510 4 1360x80x60 cage two-hand
CH-511 2 160x80x20 cage pocket
CH-512 2 56x50x49 cage pocket
CH-513 4 90x47x30 cage pocket
CH-521 2 930x120x6 cage hand
CH-522 2 88x80x80 cage pocket
CH-523 2 76x76x8 cage pocket
CH-524 2 410x281x56 cage pocket
CH-531 1 421x144x76 cage hand
CH-532 1 51x44x44 cage pocket
CH-533 1 124x118x16 cage pocket
CH-534 1 128x128x12 cage pocket
CH-535 1 147x147x18 cage pocket
CH-541 1 90x90x18 cage pocket
CH-542 1 44x44x10 cage pocket
CH-543 1 94x94x28 cage pocket
CH-544 1 1813x1453x615 cage pocket
CH-551 2 1550x619x29 cage two-hand
CH-552 1 1360x930x30 cage two-hand
CH-553 1 1360x309x30 cage two-hand
CH-554 4 1163x150x20 cage hand
CH-555 2 1413x200x20 cage hand
CH-556 2 1550x300x20 cage two-hand
CH-557 1 1360x1123x20 cage two-hand
CH-558 1 1360x330x20 cage two-hand
CH-559 2 1360x775x20 cage two-hand
CH-561 20 45x22x22 cage pocket
CH-571 2 1310x608x19 cage hand
CH-572 4 1146x99x27 cage hand
CH-573 1 1160x927x19 cage two-hand
CH-574 1 1160x1027x19 cage two-hand
CH-575 1 1198x694x18 cage two-hand
CH-576 1 1198x674x18 cage two-hand
CH-577 2 1310x178x19 cage hand
CH-578 2 1400x98x14 cage hand
CH-579 1 1158x326x14 cage hand
CH-581 2 950x100x40 cage hand
CH-582 2 40x34x18 cage pocket
CH-583 2 370x42x36 cage hand
CH-584 2 90x90x30 cage pocket
CH-585 1 49x40x40 cage pocket
CH-586 1 60x60x30 cage pocket
CH-601-L 1 1437x40x40 door two-hand
CH-601-R 1 1437x40x40 door two-hand
CH-602 2 920x40x40 door two-hand
CH-603 2 920x40x40 door two-hand
CH-604 8 52x32x26 door hand
CH-605 1 1385x952x4 door two-hand
CH-606 1 1428x989x14 door hand
CH-607 1 40x40x38 door hand
CH-608 4 59x46x30 door hand
CH-609 2 225x16x16 door hand
CH-610 2 105x27x27 door pocket
CH-611 2 57x28x27 door hand
CH-612 1 237x110x16 door hand
CH-613 1 118x24x24 door hand
CH-614 1 8x5x5 door pocket
CH-615 1 56x56x8 door hand
CH-616 2 133x48x10 door hand
CH-617 1 113x110x3 door hand
CH-618 4 42x37x14 door pocket
CH-619 2 163x123x8 door hand
CH-620 2 171x48x20 door hand
CH-621 1 994x321x29 door two-hand
CH-622 1 1146x994x4 door two-hand
CH-623 4 270x250x39 door hand
CH-624 8 24x18x18 door pocket
CH-625 3 28x20x20 door pocket
CH-626 4 80x46x31 door hand
CH-627 4 31x20x20 door pocket
CH-628 2 160x90x68 door hand
CH-629 2 172x22x22 door hand
CH-630 4 32x32x3 door pocket
CH-631 2 76x36x31 door hand
CH-632 2 331x42x36 door hand
CH-633 2 54x36x36 door hand
CH-634 2 30x30x21 door hand
CH-635 2 379x23x16 door hand
CH-636 2 36x36x32 door hand
CH-637 2 62x24x22 door hand
CH-638 2 20x10x10 door pocket
CH-651 2 1220x76x55 screens hand
CH-652 2 455x76x55 screens hand
CH-653 8 120x100x6 screens pocket
CH-654 1 1170x41x20 screens hand
CH-655 3 76x28x28 screens pocket
CH-656 3 44x16x14 screens pocket
CH-658 1 1214x559x4 screens hand
CH-659 2 80x80x26 screens hand
CH-660 10 44x12x12 screens pocket
CH-661 2 120x90x9 screens hand
CH-662 8 15x10x10 screens pocket
CH-663 8 447x40x12 screens hand
CH-664 8 419x23x5 screens pocket
CH-665 16 116x116x18 screens pocket
CH-666 1 1140x24x24 screens hand
CH-667 1 1106x451x1 screens hand
CH-669 1 1128x473x6 screens two-hand
CH-670 1 1128x473x4 screens hand
CH-671 12 24x21x16 screens pocket
CH-673 3 45x18x18 screens pocket
CH-674 3 213x18x6 screens pocket
CH-675 1 292x44x24 screens hand
CH-676 1 82x40x10 screens pocket
CH-681 2 840x76x55 screens hand
CH-682 2 540x76x55 screens hand
CH-683 1 834x644x4 screens hand
CH-684 2 760x24x24 screens hand
CH-685 1 726x536x1 screens hand
CH-686 1 748x558x6 screens hand
CH-687 1 748x558x4 screens hand
CH-688 1 356x144x35 screens hand
CH-701 2 588x76x32 seat two-hand
CH-702 2 400x96x91 seat two-hand
CH-703 4 476x32x12 seat hand
CH-704 2 102x15x15 seat pocket
CH-705 4 29x15x15 seat pocket
CH-706 4 21x21x12 seat pocket
CH-707 1 367x333x24 seat hand
CH-708 2 607x189x30 seat hand
CH-709 1 436x45x44 seat hand
CH-710 2 194x73x27 seat hand
CH-711 8 34x28x21 seat pocket
CH-712 2 25x22x20 seat pocket
CH-713 2 376x115x20 seat hand
CH-714 2 36x32x27 seat pocket
CH-715 1 759x475x224 seat two-hand
CH-716 1 475x435x25 seat two-hand
CH-717 2 104x89x33 seat hand
CH-718-A 2 83x63x58 seat hand
CH-718-B 2 92x83x58 seat hand
CH-719 4 48x46x37 seat pocket
CH-720 2 486x31x15 seat hand
CH-721 8 480x39x24 seat pocket
CH-722 1 102x93x81 seat hand
CH-723 1 58x56x56 seat hand
CH-724 1 94x10x10 seat pocket
CH-725 1 41x41x5 seat pocket
CH-726 1 47x14x5 seat pocket
CH-727 1 38x38x8 seat pocket
CH-728 1 44x44x13 seat pocket
CH-729 1 318x156x79 seat hand
CH-730 2 72x68x62 seat hand
CH-731 2 600x16x16 seat hand
CH-732 1 270x170x24 seat hand
CH-733 2 15x15x12 seat pocket
CH-734 1 390x386x64 seat hand
CH-735 1 704x390x264 seat hand
CH-736 1 240x179x64 seat hand
CH-737 4 309x159x63 seat hand
CH-738 2 289x183x126 seat hand
CH-739 2 560x504x66 seat hand
CH-740 1 145x46x40 seat hand
CH-741 1 176x34x31 seat hand
CH-742 4 50x34x3 seat pocket
CH-743 6 30x16x12 seat pocket
CH-744 1 88x88x21 seat hand
CH-745 1 76x67x9 seat pocket
CH-746 1 24x24x8 seat pocket
CH-747 1 30x30x17 seat pocket
CH-748 1 88x88x3 seat pocket
CH-749-A 1 50x40x28 seat pocket
CH-749-B 1 232x101x40 seat hand
CH-751 2 171x168x14 sticks hand
CH-752 2 171x168x22 sticks hand
CH-753 4 37x37x9 sticks pocket
CH-754 2 219x32x32 sticks hand
CH-755 6 38x38x1 sticks pocket
CH-756 4 114x54x21 sticks hand
CH-757 4 70x8x8 sticks pocket
CH-758 2 152x107x44 sticks hand
CH-759 2 30x6x6 sticks pocket
CH-760 8 156x14x14 sticks pocket
CH-761 8 30x14x14 sticks pocket
CH-762 4 36x24x24 sticks pocket
CH-763 2 8x8x8 sticks pocket
CH-764 2 9x7x7 sticks pocket
CH-765 2 12x12x10 sticks pocket
CH-766 2 68x68x5 sticks pocket
CH-767 2 72x72x5 sticks pocket
CH-768 2 40x40x4 sticks pocket
CH-769 2 40x40x25 sticks pocket
CH-770 2 62x54x10 sticks pocket
CH-771 4 62x38x24 pedals,sticks pocket
CH-772 2 470x171x43 sticks hand
CH-773 2 296x198x28 sticks hand
CH-774-L 2 103x40x22 sticks hand
CH-774-R 2 103x40x22 sticks hand
CH-775 2 34x26x10 sticks pocket
CH-776 4 17x16x14 sticks pocket
CH-777 2 16x16x11 sticks pocket
CH-778-1 2 309x199x40 sticks pocket
CH-778-2 2 182x122x84 sticks pocket
CH-778-3 2 234x82x34 sticks pocket
CH-779-1 2 96x96x33 sticks pocket
CH-779-2 2 102x102x5 sticks pocket
CH-779-3 2 192x176x11 sticks hand
CH-779-4 4 175x156x57 sticks hand
CH-781 1 570x345x41 pedals hand
CH-782 4 62x18x18 pedals pocket
CH-783 1 140x125x95 pedals hand
CH-784 2 95x55x37 pedals hand
CH-785 1 506x20x20 pedals hand
CH-786 2 306x152x80 pedals hand
CH-787 4 25x25x21 pedals pocket
CH-788 2 59x56x10 pedals pocket
CH-789 2 144x34x34 pedals hand
CH-790 2 112x8x8 pedals hand
CH-791 2 20x20x12 pedals pocket
CH-792 2 26x26x24 pedals pocket
CH-793 2 110x34x34 pedals pocket
CH-794 2 61x34x34 pedals hand
CH-795 2 18x12x12 pedals pocket
CH-796 2 217x112x44 pedals pocket
CH-797 1 570x236x88 pedals hand
CH-798 1 177x162x36 pedals pocket
CH-801 2 440x170x140 sockets two-hand
CH-802 2 1150x620x25 sockets two-hand
CH-803 2 1125x620x25 sockets two-hand
CH-804 4 600x445x25 sockets two-hand
CH-805 2 570x550x140 sockets crane
CH-806 4 570x300x25 sockets two-hand
CH-811 2 933x930x374 sockets crane
CH-812 2 613x470x284 sockets two-hand
CH-813 6 613x470x372 sockets two-hand
CH-814 2 260x258x125 sockets hand
CH-821 8 449x371x369 sockets hand
CH-822 2 141x140x70 sockets pocket
CH-823 2 109x70x59 sockets pocket
CH-824 2 797x209x19 sockets pocket
CH-825 2 735x716x214 sockets two-hand
CH-826 2 71x39x22 sockets pocket
CH-831 2 287x246x220 sockets two-hand
CH-832 2 573x225x80 sockets two-hand
CH-833 2 350x309x152 sockets two-hand
CH-834 2 992x439x234 sockets two-hand
CH-835 6 130x113x108 sockets hand
CH-836 12 53x53x30 sockets pocket
CH-837 6 113x40x40 sockets hand
CH-838 2 273x124x67 sockets hand
CH-839 2 89x69x60 sockets pocket
CH-841 4 945x615x184 sockets crane
CH-842 4 702x457x148 sockets hand
CH-843 4 568x370x35 sockets pocket
CH-844 4 41x41x34 sockets pocket
CH-845 2 420x130x70 sockets hand
CH-846 2 947x918x625 sockets hand
CH-847 2 987x705x422 sockets hand
CH-848 2 495x235x137 sockets hand
CH-849 2 76x76x63 sockets pocket
CH-851-A 2 620x243x163 intake two-hand
CH-851-B 2 1060x304x77 intake two-hand
CH-851-C 2 720x282x182 intake two-hand
CH-851-D 2 1040x216x97 intake two-hand
CH-852 8 73x67x32 intake pocket
CH-853 2 89x49x39 intake pocket
CH-854-A 2 328x97x95 intake hand
CH-854-B 2 330x111x96 intake hand
CH-855 12 18x16x14 intake pocket
CH-856-A 2 434x309x102 intake two-hand
CH-856-B 2 853x239x162 intake two-hand
CH-856-C 2 503x332x141 intake two-hand
CH-856-D 2 814x332x93 intake two-hand
CH-857 8 98x36x15 intake pocket
CH-858 6 787x213x65 intake two-hand
CH-859 8 22x19x18 intake pocket
CH-860 8 16x15x9 intake pocket
CH-861 8 20x19x9 intake pocket
CH-862 2 96x86x58 intake pocket
CH-863 2 69x52x40 intake pocket
CH-864 2 284x120x62 intake hand
CH-865 2 952x593x14 intake two-hand
CH-866 4 599x135x72 intake hand
CH-867 8 364x8x8 intake hand
CH-868 2 424x424x111 intake two-hand
CH-869 8 22x22x21 intake pocket
CH-870 2 109x109x60 intake hand
CH-871 12 56x23x18 intake pocket
CH-872 2 128x128x120 intake hand
CH-873 4 42x42x12 intake pocket
CH-874 2 206x26x26 intake hand
CH-875 4 30x6x6 intake pocket
CH-876 2 66x66x56 intake hand
CH-877 2 128x128x26 intake hand
CH-878-A 2 110x110x56 intake hand
CH-878-B 14 157x124x52 intake pocket
CH-878-C 2 108x108x4 intake pocket
CH-879-A 8 106x106x49 intake hand
CH-879-B 2 380x380x4 intake hand
CH-879-C 2 340x32x32 intake hand
CH-879-D 2 525x500x266 intake pocket
CH-879-E 2 40x40x34 intake pocket
CH-879-F 2 865x539x63 intake two-hand
CH-879-G 2 811x501x4 intake hand
CH-879-H 2 811x501x43 intake hand
CH-879-J 2 811x501x4 intake pocket
CH-879-K 2 1024x658x125 intake hand
CH-881-A 1 955x18x18 hatch two-hand
CH-881-B 2 149x64x32 hatch hand
CH-881-C 1 125x57x30 hatch hand
CH-881-D 2 108x89x30 hatch hand
CH-882 2 138x44x36 hatch pocket
CH-883 6 28x28x20 hatch pocket
CH-884 2 88x62x44 hatch hand
CH-885-A 1 124x90x90 hatch hand
CH-885-B 1 111x91x91 hatch hand
CH-885-C 1 23x20x20 hatch pocket
CH-885-D 9 25x25x20 hatch pocket
CH-885-E 3 66x66x55 hatch pocket
CH-886-A 1 68x68x48 hatch pocket
CH-886-B 3 68x68x4 hatch pocket
CH-886-C 3 80x80x4 hatch pocket
CH-886-D 1 60x60x8 hatch pocket
CH-886-E 1 42x42x9 hatch pocket
CH-887-A 1 90x90x77 hatch hand
CH-887-B 1 534x18x18 hatch hand
CH-887-C 1 91x91x20 hatch pocket
CH-887-D 1 895x109x100 hatch two-hand
CH-888 2 343x136x54 hatch two-hand
CH-889-A 1 22x6x5 hatch pocket
CH-889-B 1 62x62x27 hatch pocket
CH-890-A 6 1132x62x44 hatch hand
CH-890-B 2 1576x186x40 hatch two-hand
CH-890-C 12 46x12x12 hatch pocket
CH-891-A 1 1487x990x110 hatch two-hand
CH-892-A 1 1200x563x179 hatch two-hand
CH-892-B 1 1200x568x186 hatch two-hand
CH-892-C 1 1200x583x187 hatch two-hand
CH-893-A 2 560x150x78 hatch hand
CH-893-B 2 400x22x22 hatch hand
CH-893-C 2 56x54x40 hatch pocket
CH-894-A 1 51x30x28 hatch pocket
CH-894-B 1 34x26x24 hatch pocket
CH-894-C 1 1621x937x131 hatch pocket
CH-895-A 1 1673x1174x126 hatch two-hand
CH-895-B 1 27x27x27 hatch pocket
CH-895-C 1 1651x1165x123 hatch hand
CH-896 1 112x112x27 hatch hand
CH-897 1 35x28x28 hatch pocket
CH-901 2 2684x967x30 front two-hand
CH-902-A 2 906x823x20 front hand
CH-902-B 2 1333x1009x20 front two-hand
CH-902-C 2 1633x1065x20 front two-hand
CH-902-D 2 1373x252x20 front hand
CH-903 2 2450x240x50 front two-hand
CH-904 2 1560x372x80 front hand
CH-905 2 2684x1082x30 front two-hand
CH-906-A 2 149x44x44 front pocket
CH-906-B 2 52x52x40 front pocket
CH-906-C 2 84x37x37 front pocket
CH-906-D 2 60x21x21 front pocket
CH-906-E 2 1515x467x117 front hand
CH-906-F 2 328x40x30 front pocket
CH-906-G 1 18x12x12 front pocket
CH-906-H 1 936x848x703 front hand
CH-906-J 2 41x41x38 front pocket
CH-907 4 410x160x140 front hand
CH-907-S 4 160x120x22 front pocket
CH-908-L 1 1357x1017x620 front two-hand
CH-908-R 1 1357x1017x620 front two-hand
CH-909-L 1 762x620x599 front two-hand
CH-909-R 1 762x620x599 front two-hand
CH-910-L 1 897x766x285 front two-hand
CH-910-R 1 897x766x285 front two-hand
CH-911-L 1 797x768x300 front two-hand
CH-911-R 1 797x768x300 front two-hand
CH-912-L 1 840x710x423 front two-hand
CH-912-R 1 840x710x423 front two-hand
CH-913-L 1 1474x897x398 front two-hand
CH-913-R 1 1474x897x398 front two-hand
CH-914-L 1 1616x777x351 front two-hand
CH-914-R 1 1616x777x351 front two-hand
CH-915-L 1 1396x346x84 front two-hand
CH-915-R 1 1396x346x84 front two-hand
CH-916-L 1 976x385x64 front two-hand
CH-916-R 1 976x385x64 front two-hand
CH-917-L 1 1428x1100x559 front two-hand
CH-917-R 1 1428x1100x559 front two-hand
CH-918-A 40 67x48x48 front pocket
CH-918-B 2 450x105x100 front hand
CH-918-C 2 1620x354x14 front hand
CH-918-D 4 1400x79x30 front hand
CH-918-E 8 105x70x70 front pocket
CH-919-A 1 1200x877x40 front two-hand
CH-919-B 2 1640x993x40 front two-hand
CH-919-C 1 1200x996x60 front two-hand
CH-919-D 1 1120x830x5 front hand
CH-919-E 1 1120x880x40 front two-hand
CH-919-F 2 88x70x43 front pocket
CH-919-G 2 294x140x64 front hand
CH-919-H 1 800x100x100 front hand
CH-919-J 1 35x28x28 front pocket
CH-919-K 1 35x28x28 front pocket
CH-921 2 1996x185x40 top two-hand
CH-922 1 2920x185x80 top two-hand
CH-923 2 915x185x80 top hand
CH-924 4 915x280x50 top hand
CH-925 2 2052x158x40 top two-hand
CH-926 4 260x260x165 top hand
CH-927 2 1810x360x60 top two-hand
CH-927-B 4 110x50x50 top pocket
CH-928 2 1800x36x9 top pocket
CH-929 2 1660x1010x30 top two-hand
CH-930 2 1579x1049x240 top two-hand
CH-931 2 1579x1049x240 top two-hand
CH-932-A 1 1500x200x180 top two-hand
CH-932-B 1 1500x180x100 top two-hand
CH-932-C 2 1100x250x180 top two-hand
CH-932-D 2 500x450x180 top hand
CH-932-E 2 500x350x180 top hand
CH-933-A 1 1140x630x20 top two-hand
CH-933-B 2 960x660x55 top hand
CH-933-C 1 1140x297x20 top hand
CH-933-D 1 1140x954x660 top two-hand
CH-934-A 2 60x60x40 top pocket
CH-934-B 4 80x60x60 top pocket
CH-935 2 1950x40x40 backs two-hand
CH-936-A 2 475x468x40 backs hand
CH-936-B 2 1425x341x40 backs two-hand
CH-937-A 2 532x40x40 backs hand
CH-937-B 2 950x40x40 backs hand
CH-937-C 2 1031x40x40 backs hand
CH-937-D 2 1218x40x40 backs hand
CH-938 2 676x260x250 backs two-hand
CH-939-L 1 1113x998x20 backs two-hand
CH-939-R 1 1113x998x20 backs two-hand
CH-940-L 1 1300x897x20 backs two-hand
CH-940-R 1 1300x897x20 backs two-hand
CH-941-L 1 1360x639x386 backs two-hand
CH-941-R 1 1360x639x386 backs two-hand
CH-942-L 1 1349x344x273 backs two-hand
CH-942-R 1 1349x344x273 backs two-hand
CH-943 2 250x80x60 backs hand
CH-944 2 1840x40x3 backs pocket
CH-945-A 2 808x350x8 backs hand
CH-945-B 2 962x400x8 backs hand
CH-945-C 2 1146x790x8 backs hand
CH-946 2 353x44x44 backs hand
CH-947 2 60x60x55 backs pocket
CH-951-A 1 1604x500x212 belly two-hand
CH-951-B 1 1852x500x212 belly two-hand
CH-951-C 1 2100x500x212 belly two-hand
CH-952 6 486x207x201 belly hand
CH-953 6 487x201x20 belly hand
CH-954 4 19x16x16 belly pocket
CH-955 1 450x16x16 belly hand
CH-956 2 65x51x28 belly hand
CH-957 2 20x15x6 belly pocket
CH-958 1 260x105x60 belly hand
CH-959 2 800x348x29 belly two-hand
CH-960 2 760x333x29 belly two-hand
CH-961 4 34x26x20 belly pocket
CH-962 4 29x20x8 belly pocket
CH-963 2 840x355x12 belly two-hand
CH-964 4 57x43x22 belly hand
CH-965 8 27x27x9 belly pocket
CH-966 8 28x15x15 belly pocket
CH-967 2 2020x50x39 belly two-hand
CH-968-A 2 140x127x60 belly hand
CH-968-B 2 282x140x86 belly hand
CH-968-C 2 440x190x70 belly hand
CH-969 12 22x19x19 belly pocket
CH-970-A 2 94x67x44 belly hand
CH-970-B 2 80x80x37 belly hand
CH-970-C 2 213x76x28 belly hand
CH-970-D 2 65x16x16 belly pocket
CH-970-E 2 55x18x18 belly pocket
CH-971 2 141x84x77 belly hand
CH-972 2 72x12x12 belly pocket
CH-973-A 2 125x61x22 belly hand
CH-973-B 1 1970x16x16 belly hand
CH-973-C 2 27x27x19 belly pocket
CH-973-D 1 93x53x20 belly hand
CH-973-E 2 97x51x22 belly hand
CH-974-A 2 255x175x45 belly two-hand
CH-974-B 2 116x62x45 belly hand
CH-977-A 1 2200x700x310 belly two-hand
CH-977-B 2 476x225x100 belly hand
CH-977-C 1 1440x133x40 belly hand
CH-977-D 2 670x260x215 belly hand
CH-977-E 2 230x17x17 belly pocket
CH-977-F 6 33x33x29 belly pocket
CH-977-G 2 98x26x26 belly pocket
CH-977-H 2 30x30x28 belly pocket
CH-978-A 2 1880x850x300 belly two-hand
CH-978-B 2 1880x950x547 belly two-hand
CH-978-C 4 1742x830x30 belly two-hand
CH-978-D 2 688x76x43 belly hand
CH-978-E 4 63x22x22 belly pocket
CH-978-F 4 740x206x60 belly two-hand
CH-978-G 4 180x116x40 belly hand
CH-979-A 2 67x51x7 belly pocket
CH-979-B 6 15x14x10 belly pocket
D-04030 5 30x14x4 belly pocket
D-06018 4 20x10x10 door pocket
D-06020 15 20x6x6 mounts,seat,sticks pocket
D-06024 2 24x6x6 hatch pocket
D-06025 2 22x6x6 belly pocket
D-06030 17 30x6x6 door,screens,seat pocket
D-06036 6 36x8x6 hatch pocket
D-08020 11 24x14x14 dock,intake pocket
D-08030 4 30x8x8 pedals pocket
D-08040 10 40x8x8 mounts,seat pocket
D-08045 4 44x23x8 belly pocket
D-08050 2 50x8x8 sticks pocket
D-10046 4 47x16x16 door pocket
D-12022 4 22x12x12 sticks pocket
D-12080 4 80x12x12 cage pocket
D-16060 10 60x16x16 dock,front pocket
D-16080 16 81x36x16 floor,sockets,top pocket
D-16250 4 250x16x16 base hand
D-18150 2 150x21x21 hatch hand
D-20060 2 60x20x20 neck pocket
D-20080 4 80x20x20 base pocket
D-20100 4 100x20x19 floor pocket
D-20110 4 110x20x20 dock pocket
D-20170 6 170x20x20 sockets pocket
D-20240 6 240x20x20 skeleton hand
D-20260 4 260x20x20 skeleton hand
D-30150 4 150x30x30 front hand
D-30220 8 220x30x30 skeleton hand
D-30440 2 440x30x30 skeleton hand
D-40120 4 120x40x40 base hand
D-40210 4 210x40x40 skeleton hand
D-40270 4 270x40x40 sockets hand
G-01 4 13x11x10 sockets,wheels pocket
H-06010 10 16x14x10 belly pocket
H-06012 99 19x18x10 door,hatch,intake,screens pocket
H-06016 103 32x13x10 belly,cage,dock,floor,hatch,intake,mounts,pedals,seat,sticks,wheels pocket
H-06020 10 26x10x10 intake,neck pocket
H-06025 77 32x18x10 belly,cage,door,seat,wheels pocket
H-06030 22 37x13x10 intake,sticks pocket
H-06035 4 40x19x10 belly pocket
H-06040 30 46x38x10 belly,dock,neck,seat pocket
H-06050 16 56x19x16 intake pocket
H-06060 8 66x12x10 hatch,wheels pocket
H-06080 2 86x14x10 hatch pocket
H-08012 2 20x13x13 door pocket
H-08016 2 24x12x12 dock pocket
H-08020 42 34x25x16 front,pedals,sockets,sticks,top pocket
H-08025 26 36x22x13 belly,dock,hatch,seat pocket
H-08030 14 43x24x16 cage,intake,neck,sockets pocket
H-08040 8 48x13x13 cage,dock pocket
H-08050 27 58x40x12 backs,neck pocket
H-08060 4 68x12x12 front,neck pocket
H-10020 2 30x15x15 neck pocket
H-10025 11 35x16x16 base,dock,door pocket
H-10030 8 40x15x15 pedals,sticks pocket
H-10035 7 45x15x15 seat pocket
H-10040 34 50x16x16 cage,dock,floor,skeleton pocket
H-10050 36 60x47x16 cage,front,sockets pocket
H-10060 62 70x58x16 backs,dock,front,top,wheels pocket
H-10075 12 86x19x16 hatch pocket
H-10080 6 90x15x15 backs pocket
H-10090 2 100x15x15 front pocket
H-12030 16 42x18x18 mounts,sockets pocket
H-12040 32 54x28x19 floor,front,seat,skeleton,sockets pocket
H-12050 112 64x35x19 base,belly,dock,front,neck,skeleton,sockets pocket
H-12060 20 72x19x19 backs,hatch,top pocket
H-12080 20 92x19x19 belly,dock,top pocket
H-12090 14 102x18x18 base pocket
H-12100 4 112x18x18 skeleton pocket
H-12120 8 132x18x18 backs pocket
H-12150 4 162x18x18 top pocket
H-16030 8 46x24x24 front pocket
H-16040 8 56x26x26 floor pocket
H-16050 50 66x24x24 dock,skeleton,sockets pocket
H-16060 12 79x39x24 neck,sockets pocket
H-16080 6 96x24x24 base pocket
H-16100 24 117x49x24 skeleton,sockets pocket
H-16120 18 136x24x24 skeleton,top pocket
H-16150 8 166x24x24 front pocket
H-16160 10 176x24x24 base pocket
H-20060 22 80x30x30 base,dock,skeleton pocket
H-20100 8 122x66x61 sockets pocket
H-20120 6 140x30x30 skeleton pocket
H-20160 18 180x30x30 base pocket
H-24100 16 124x36x36 front,neck,skeleton pocket
H-24140 4 164x36x36 base pocket
H-24200 8 224x87x36 sockets pocket
H-24300 8 324x36x36 sockets pocket
N-08 32 16x15x13 belly,door,intake,pedals pocket
N-10 4 19x17x14 dock,sockets pocket
N-16 8 30x30x16 belly,floor pocket
N-20 2 35x30x16 wheels pocket
N-24 9 41x36x19 dock,door pocket
N-36 4 62x54x38 base,skeleton pocket
OR-008 2 12x12x2 pedals pocket
OR-010 5 17x15x13 screens,sockets pocket
OR-016 3 21x21x5 door pocket
OR-020 2 20x20x2 pedals pocket
OR-026 5 31x31x7 door pocket
OR-050 2 54x54x2 wheels pocket
OR-150 1 147x147x4 cage pocket
OR-280 1 360x320x4 neck pocket
OR-400 1 401x401x8 neck pocket
OR-754 2 764x739x203 sockets pocket
P-02012 4 12x2x2 door pocket
P-02016 8 16x5x4 intake pocket
P-03020 2 20x3x3 seat pocket
P-06070 4 70x6x6 skeleton pocket
R-10 10 18x18x1 belly,door,screens,seat pocket
R-12 8 20x20x2 dock,wheels pocket
R-120 2 136x136x4 dock pocket
R-14 2 23x23x1 belly pocket
R-16 3 22x22x1 door pocket
R-18 3 25x25x2 hatch pocket
R-20 8 29x29x2 intake,pedals,sticks pocket
R-25 2 34x34x1 wheels pocket
R-40 14 52x52x2 sockets pocket
R-732 2 749x725x201 sockets hand
W-08 8 18x18x2 intake pocket
W-10 16 20x20x2 door,pedals,seat,sticks pocket
W-12 12 24x24x2 mounts,seat pocket
W-16 24 30x30x3 floor,skeleton,top pocket
W-20 10 38x38x3 skeleton,wheels pocket
W-24 40 46x46x15 base,dock,front,neck,skeleton,sockets pocket
W-36 6 68x68x6 base,skeleton pocket
"""
# BP3 storage already counts both engines. Last field is kg each.
PACK = """\
BP-113 2 59x44x37 pump drawer 0.02
BP-170 4 115x28x24 chamber drawer 0.07
BP-184 2 98x74x40 chamber drawer 0.59
BP-222 2 90x75x60 thrust drawer 0.21
BP-224 2 118x116x116 thrust drawer 1.19
BP-233 4 68x64x48 thrust drawer 0.11
BP-270 2 60x25x22 bell drawer 0.16
BP-431 2 86x70x52 swivel drawer 0.49
BP-447 2 72x72x8 gears drawer 0.02
BP-538 2 80x80x21 fan drawer 0.07
BP-539 2 110x20x11 fan drawer 0.01
BP-561 2 90x60x60 topframe drawer 0.18
BP-571 2 105x87x42 topframe drawer 0.1
BP-613 2 116x46x37 nose drawer 0.11
BP-615 2 64x58x28 nose drawer 0.03
BP-724 8 99x99x50 lines drawer 0.24
BP-741 8 30x30x26 lines drawer 0.01
BP-742 2 98x31x31 lines drawer 0.09
B-25047 4 47x47x14 swivel drawer 0.14
B-30062 8 62x62x16 fan,pump drawer 0.28
B-35062 2 62x62x14 gears drawer 0.22
B-40080 2 80x80x18 gears drawer 0.51
B-50090 2 90x90x20 gears drawer 0.65
D-04028 2 28x4x4 beam drawer 0.0
D-06040 8 40x6x6 fan drawer 0.01
D-08020 22 20x8x8 bell,pump drawer 0.01
D-08025 14 25x8x8 beam,nose drawer 0.01
D-08030 8 30x8x8 thrust drawer 0.01
D-08060 16 60x8x8 band drawer 0.02
D-10024 32 24x10x10 shells drawer 0.01
D-10030 2 31x14x11 chamber drawer 0.02
D-10032 2 32x10x10 beam drawer 0.02
D-108040 9 40x10x8 gears drawer 0.02
D-12024 32 24x12x12 shells drawer 0.02
D-12040 8 40x12x12 thrust drawer 0.04
D-12045 4 57x12x12 beam drawer 0.04
D-12050 16 50x12x12 topframe drawer 0.04
D-12150 2 150x12x12 beam drawer 0.13
D-16100 8 100x16x16 arms drawer 0.16
D-20055 2 55x20x20 band drawer 0.13
D-24040 4 40x24x24 topframe drawer 0.13
D-24090 16 90x24x23 arms drawer 0.33
D-24120 4 120x24x23 arms drawer 0.41
G-01 6 20x10x10 arms,spine drawer 0.01
H-06012 12 16x9x9 covers drawer 0.01
H-06016 268 22x10x10 chamber,fan,nose,pump,swivel,thrust,topframe drawer 0.01
H-06020 37 25x9x9 gears,spine drawer 0.01
H-06025 34 30x9x9 covers,lines,nose drawer 0.01
H-06050 8 54x9x9 covers drawer 0.01
H-06060 20 66x9x9 swivel drawer 0.02
H-08016 100 22x12x12 bell,fins,shells,spine drawer 0.01
H-08020 23 26x12x12 beam,spine drawer 0.01
H-08025 154 33x13x13 band,bell,chamber,fan,fins,pump,thrust drawer 0.02
H-08030 6 36x12x12 covers drawer 0.02
H-08035 2 43x12x12 thrust drawer 0.02
H-08040 24 48x12x12 beam,nose,thrust drawer 0.02
H-08090 2 96x12x12 beam drawer 0.04
H-08100 16 108x13x13 pump drawer 0.04
H-10020 16 30x15x15 swivel drawer 0.03
H-10025 90 32x15x15 arms,beam,covers,gears,spine drawer 0.03
H-10035 56 45x16x16 chamber,thrust drawer 0.04
H-10040 32 50x16x16 beam,swivel,thrust drawer 0.04
H-10050 12 60x16x16 bell drawer 0.04
H-10100 4 107x15x15 beam drawer 0.07
H-12025 16 37x18x18 arms drawer 0.05
H-12030 4 39x18x18 gears drawer 0.04
H-12035 108 49x22x19 bell,chamber,thrust drawer 0.06
H-12040 178 52x19x19 arms,nose,thrust,topframe drawer 0.06
H-12060 8 69x18x18 gears drawer 0.07
H-12070 4 79x18x18 spine drawer 0.07
H-12080 60 92x18x18 nose,topframe drawer 0.09
H-12160 2 172x19x19 fan drawer 0.16
H-16055 24 71x25x25 thrust drawer 0.15
H-16060 26 76x24x23 arms,swivel drawer 0.16
H-20060 16 80x30x29 arms drawer 0.25
N-08 6 15x13x7 covers drawer 0.01
N-10 12 20x17x8 bell drawer 0.01
N-12 24 21x18x10 beam,fins,spine,topframe drawer 0.02
N-16 6 28x24x13 swivel drawer 0.04
N-20 8 35x30x16 arms drawer 0.08
OR-016 1 24x24x3 gears drawer 0.0
OR-028 4 28x28x3 thrust drawer 0.0
OR-037 8 38x30x30 chamber drawer 0.0
OR-038 4 38x38x4 thrust,topframe drawer 0.0
OR-066 2 67x67x4 thrust drawer 0.0
OR-068 2 70x70x4 chamber drawer 0.0
OR-072 4 72x72x3 pump drawer 0.0
OR-080 2 80x80x3 thrust drawer 0.0
OR-098 2 98x98x2 pump drawer 0.0
OR-120 2 149x149x2 lines drawer 0.01
P-03025 10 25x3x3 band,covers drawer 0.0
R-100 8 102x102x2 lines drawer 0.05
R-110 2 120x120x4 spine drawer 0.09
R-16 8 23x23x2 bell drawer 0.0
R-44 1 54x54x3 gears drawer 0.02
R-50 2 58x58x3 gears drawer 0.02
R-62 4 68x68x1 fan,pump drawer 0.01
R-80 4 80x80x2 thrust,topframe drawer 0.04
W-08 16 17x17x2 topframe drawer 0.0
W-10 12 21x21x2 bell drawer 0.0
W-12 26 24x24x3 spine,thrust,topframe drawer 0.01
W-16 24 30x30x3 thrust drawer 0.01
W-20 4 40x40x3 arms drawer 0.02
W-24 3 44x44x4 band,gears drawer 0.03
BP-102 40 46x21x18 pump drawer 0.05
BP-105 2 47x47x16 pump drawer 0.1
BP-109 2 60x60x20 pump drawer 0.02
BP-110 2 38x38x30 pump drawer 0.1
BP-111 2 61x61x24 pump drawer 0.05
BP-112 2 58x58x6 pump drawer 0.02
BP-114 2 56x56x30 pump drawer 0.16
BP-115 2 58x58x8 pump drawer 0.01
BP-118 2 44x44x28 pump drawer 0.22
BP-119 2 22x5x4 pump drawer 0.0
BP-121 2 34x33x9 pump drawer 0.01
BP-122 2 32x28x14 pump drawer 0.05
BP-132 2 57x57x6 pump drawer 0.03
BP-152 2 58x45x28 chamber drawer 0.12
BP-153 2 34x33x27 chamber drawer 0.07
BP-154 2 53x40x36 chamber drawer 0.07
BP-155 2 20x20x16 chamber drawer 0.01
BP-160 16 124x51x32 chamber drawer 0.54
BP-166 24 87x43x19 chamber drawer 0.12
BP-168 36 46x25x22 chamber drawer 0.09
BP-178 12 50x46x39 chamber drawer 0.13
BP-179 2 92x83x68 chamber drawer 0.86
BP-182 8 67x67x8 chamber drawer 0.11
BP-183 8 83x72x24 chamber drawer 0.35
BP-186 2 130x130x5 chamber drawer 0.04
BP-187 2 59x59x14 chamber drawer 0.14
BP-188 2 85x85x10 chamber drawer 0.06
BP-204 4 59x32x24 thrust drawer 0.35
BP-207 4 51x36x25 thrust drawer 0.27
BP-215 2 93x80x80 thrust drawer 0.72
BP-216 2 38x38x37 thrust drawer 0.1
BP-217 2 29x27x27 thrust drawer 0.07
BP-218 2 51x51x6 thrust drawer 0.06
BP-226 10 35x23x14 thrust drawer 0.02
BP-228 12 34x15x13 thrust drawer 0.02
BP-230 2 80x80x3 thrust drawer 0.04
BP-234 4 130x96x32 thrust drawer 0.03
BP-236 8 57x57x26 thrust drawer 0.15
BP-240 16 28x18x16 thrust drawer 0.02
BP-241 2 32x31x19 thrust drawer 0.02
BP-252 8 35x35x34 bell drawer 0.05
BP-253 8 55x28x28 bell drawer 0.13
BP-254 8 36x36x20 bell drawer 0.14
BP-268 24 51x35x17 bell drawer 0.12
BP-269 4 26x25x22 bell drawer 0.07
BP-273 24 32x26x22 bell drawer 0.02
BP-305 6 76x25x25 band drawer 0.13
BP-308 20 56x56x5 band drawer 0.04
BP-310 4 24x24x24 band drawer 0.07
BP-311 4 112x60x48 band drawer 0.3
BP-312 2 66x42x40 band drawer 0.06
BP-313 8 57x49x30 band drawer 0.18
BP-314 8 55x27x27 band drawer 0.1
BP-315 8 135x68x29 band drawer 0.18
BP-345 4 190x12x12 spine drawer 0.17
BP-353 4 44x23x23 spine drawer 0.07
BP-359 1 32x24x24 spine drawer 0.04
BP-360 2 37x26x26 spine drawer 0.05
BP-393 4 88x30x30 arms drawer 0.18
BP-397 2 73x50x50 arms drawer 0.13
BP-413 4 30x30x28 swivel drawer 0.05
BP-419 4 54x52x30 swivel drawer 0.56
BP-420 2 54x54x14 swivel drawer 0.16
BP-423 4 85x40x33 swivel drawer 0.4
BP-425 2 25x22x22 swivel drawer 0.04
BP-427 12 71x26x26 swivel drawer 0.22
BP-433 2 187x70x16 swivel drawer 0.02
BP-443 1 70x70x26 gears drawer 0.61
BP-464 1 72x72x8 gears drawer 0.01
BP-465 1 37x28x24 gears drawer 0.1
BP-469 1 50x34x34 gears drawer 0.05
BP-470 1 86x24x24 gears drawer 0.09
BP-481 2 110x110x18 beam drawer 0.55
BP-483 2 66x66x66 beam drawer 0.12
BP-486 4 50x50x50 beam drawer 0.29
BP-489 2 145x120x12 beam drawer 1.61
BP-498 4 120x76x15 beam drawer 1.18
BP-501 2 55x24x24 beam drawer 0.09
BP-504 4 59x28x28 beam drawer 0.29
BP-507 2 30x30x10 beam drawer 0.04
BP-508 2 88x24x24 beam drawer 0.15
BP-515 24 110x34x33 fan drawer 0.6
BP-516 24 83x25x9 fan drawer 0.01
BP-523 20 80x30x10 fan drawer 0.19
BP-524 2 148x148x85 fan drawer 0.2
BP-525 2 129x40x40 fan drawer 0.2
BP-528 2 43x43x12 fan drawer 0.02
BP-529 2 42x36x18 fan drawer 0.11
BP-540 2 176x12x5 fan drawer 0.01
BP-541 4 82x60x34 fan drawer 0.41
BP-556 2 80x80x74 topframe drawer 0.63
BP-557 2 27x27x27 topframe drawer 0.07
BP-558 2 47x38x38 topframe drawer 0.11
BP-559 2 48x48x24 topframe drawer 0.08
BP-562 12 45x40x40 topframe drawer 0.39
BP-563 2 80x74x37 topframe drawer 0.48
BP-570 8 48x48x45 topframe drawer 0.09
BP-573 2 80x80x48 topframe drawer 0.43
BP-581 4 124x124x26 topframe drawer 0.81
BP-593 8 146x87x87 nose drawer 0.15
BP-604 24 44x19x16 nose drawer 0.06
BP-614 2 180x82x76 nose drawer 0.99
BP-632 24 117x84x10 shells drawer 0.27
BP-633 8 129x84x10 shells drawer 0.25
BP-634 32 43x27x22 shells drawer 0.01
BP-636 24 14x14x12 shells drawer 0.01
BP-668 92 13x13x12 shells drawer 0.0
BP-669 64 18x18x16 shells drawer 0.02
BP-679 2 30x24x24 fins drawer 0.08
BP-680 2 129x31x31 fins drawer 0.17
BP-681 2 32x21x21 fins drawer 0.01
BP-683 24 17x16x16 fins drawer 0.0
BP-700 2 70x54x47 covers drawer 0.42
BP-701 2 114x32x32 covers drawer 0.31
BP-702 2 40x28x28 covers drawer 0.03
BP-703 2 33x33x12 covers drawer 0.06
BP-713 4 54x28x28 covers drawer 0.07
BP-726 4 159x159x20 lines drawer 0.13
BP-727 4 119x119x14 lines drawer 1.21
BP-729 4 45x43x40 lines drawer 0.66
BP-731 4 64x22x20 lines drawer 0.01
BP-733 2 90x43x29 lines drawer 0.06
BP-734 2 167x113x20 lines drawer 0.14
BP-735-L 1 158x158x65 lines drawer 1.37
BP-735-R 1 158x158x65 lines drawer 1.37
BP-737 4 95x68x68 lines drawer 0.04
BP-738 4 138x138x35 lines drawer 0.31
BP-739 2 30x30x26 lines drawer 0.08
BP-189 2 123x123x56 chamber shelf 2.36
BP-422 2 125x58x58 swivel shelf 2.25
D-20190 10 190x20x20 arms,spine shelf 0.46
D-20300 2 300x20x20 topframe shelf 0.75
H-08380 16 388x12x12 topframe shelf 0.16
H-12130 12 142x18x18 swivel shelf 0.14
H-12290 6 299x18x18 spine shelf 0.28
H-20120 8 140x30x29 arms shelf 0.39
H-24100 2 124x36x35 arms shelf 0.5
H-24170 12 194x36x35 arms shelf 0.8
N-24 7 42x36x17 band,gears shelf 0.11
N-36 1 64x55x21 gears shelf 0.31
OR-218 6 219x219x2 pump shelf 0.01
OR-288 2 289x289x4 fan shelf 0.02
OR-327 4 331x331x4 chamber shelf 0.03
OR-410 4 412x412x4 chamber shelf 0.02
OR-552 4 552x552x3 thrust shelf 0.04
R-282 2 287x287x3 fan shelf 0.21
BP-101 2 210x210x27 pump shelf 4.07
BP-103 2 200x200x3 pump shelf 0.1
BP-104 2 329x84x84 pump shelf 1.81
BP-106 2 344x344x74 pump shelf 6.83
BP-107 2 284x284x4 pump shelf 1.87
BP-116 2 112x112x21 pump shelf 0.58
BP-117 4 190x190x34 pump shelf 1.32
BP-120 2 83x83x44 pump shelf 0.19
BP-123 2 418x413x113 pump shelf 4.48
BP-124 4 230x230x25 pump shelf 3.69
BP-125 2 270x270x66 pump shelf 2.84
BP-126 2 276x160x108 pump shelf 1.57
BP-127 2 294x294x15 pump shelf 2.57
BP-128 2 293x293x2 pump shelf 0.16
BP-129 2 413x400x98 pump shelf 12.62
BP-130 2 165x108x108 pump shelf 2.58
BP-131 4 98x98x18 pump shelf 0.19
BP-158 2 331x331x2 chamber shelf 0.34
BP-159 2 570x570x107 chamber shelf 40.86
BP-163 2 543x543x265 chamber shelf 27.82
BP-164 2 590x590x25 chamber shelf 13.12
BP-165 2 370x370x35 chamber shelf 3.99
BP-167 2 339x339x16 chamber shelf 12.36
BP-169 2 370x370x70 chamber shelf 15.45
BP-173 4 167x167x134 chamber shelf 3.34
BP-174 2 98x98x84 chamber shelf 0.96
BP-175 2 154x145x145 chamber shelf 2.91
BP-176 4 248x70x22 chamber shelf 0.04
BP-180 2 318x98x98 chamber shelf 5.26
BP-181 2 220x149x110 chamber shelf 4.61
BP-185 2 126x126x88 chamber shelf 3.29
BP-202 4 505x500x135 thrust shelf 32.98
BP-205 4 296x296x8 thrust shelf 2.24
BP-206 4 296x296x41 thrust shelf 11.63
BP-210 2 552x552x519 thrust shelf 14.23
BP-214 6 215x210x70 thrust shelf 3.51
BP-219 2 502x38x38 thrust shelf 1.98
BP-220 2 214x118x89 thrust shelf 2.78
BP-221 2 277x169x89 thrust shelf 0.03
BP-223 2 140x140x76 thrust shelf 1.0
BP-225 2 554x115x60 thrust shelf 0.41
BP-229 2 369x150x83 thrust shelf 0.01
BP-232 4 515x45x31 thrust shelf 0.24
BP-235 2 302x299x287 thrust shelf 0.05
BP-237 8 519x518x30 thrust shelf 3.98
BP-238 4 333x229x196 thrust shelf 2.47
BP-239 4 327x229x190 thrust shelf 0.03
BP-274 24 434x91x10 bell shelf 0.46
BP-302 16 109x77x68 band shelf 1.99
BP-303 2 466x87x79 band shelf 6.21
BP-304 2 165x79x64 band shelf 1.36
BP-306 2 235x39x26 band shelf 0.85
BP-307 2 89x78x67 band shelf 0.52
BP-323 6 260x178x44 spine shelf 8.02
BP-325 8 174x174x90 spine shelf 3.71
BP-330 4 140x90x80 spine shelf 2.08
BP-331-L 1 575x211x190 spine shelf 13.49
BP-331-R 1 575x211x190 spine shelf 13.49
BP-332 2 136x136x44 spine shelf 1.62
BP-334 1 156x156x28 spine shelf 2.29
BP-336 2 520x358x20 spine shelf 21.68
BP-337 2 90x90x60 spine shelf 1.4
BP-338 4 360x358x15 spine shelf 10.88
BP-344 4 158x150x40 spine shelf 3.92
BP-348 2 300x240x234 spine shelf 39.42
BP-349 2 600x240x234 spine shelf 63.08
BP-350 4 165x30x20 spine shelf 0.65
BP-351 2 360x150x96 spine shelf 9.03
BP-354 2 380x120x35 spine shelf 3.67
BP-362 1 460x200x10 spine shelf 6.3
BP-373 2 300x210x93 arms shelf 37.47
BP-376 4 180x180x150 arms shelf 6.41
BP-377 2 216x216x40 arms shelf 4.98
BP-381 4 287x57x30 arms shelf 3.52
BP-382 2 320x320x120 arms shelf 69.17
BP-385 4 400x320x100 arms shelf 56.88
BP-386 8 310x154x95 arms shelf 1.96
BP-387 4 400x210x100 arms shelf 23.13
BP-388 4 247x38x23 arms shelf 0.65
BP-394-L 1 495x125x60 arms shelf 27.73
BP-394-R 1 495x125x60 arms shelf 27.73
BP-395-L 1 470x290x155 arms shelf 64.07
BP-395-R 1 470x290x155 arms shelf 64.07
BP-396 2 369x96x14 arms shelf 3.83
BP-398-L 1 400x115x45 arms shelf 8.26
BP-398-R 1 400x115x45 arms shelf 8.26
BP-401 2 200x177x43 arms shelf 6.09
BP-412-L 2 75x62x61 swivel shelf 1.03
BP-412-R 2 75x62x61 swivel shelf 1.03
BP-414 2 264x64x64 swivel shelf 2.11
BP-415 2 370x370x20 swivel shelf 3.73
BP-416 2 370x370x86 swivel shelf 32.87
BP-417 2 370x370x6 swivel shelf 1.62
BP-429 2 239x239x16 swivel shelf 5.28
BP-432 2 348x253x52 swivel shelf 0.1
BP-434 2 499x499x3 swivel shelf 0.09
BP-435 2 520x520x47 swivel shelf 3.99
BP-441 1 108x108x78 gears shelf 2.71
BP-442 1 124x124x68 gears shelf 2.7
BP-444 1 420x356x250 gears shelf 20.37
BP-446 2 88x88x16 gears shelf 0.52
BP-449 1 292x292x77 gears shelf 20.87
BP-450 1 510x420x50 gears shelf 19.63
BP-451 1 116x116x8 gears shelf 0.4
BP-452 2 463x160x80 gears shelf 6.47
BP-453 2 239x82x12 gears shelf 0.61
BP-454-L 1 152x81x46 gears shelf 0.66
BP-454-R 1 152x81x46 gears shelf 0.66
BP-456 2 108x105x105 gears shelf 2.58
BP-457 2 124x86x30 gears shelf 0.46
BP-458 4 91x90x78 gears shelf 2.0
BP-459 2 91x86x14 gears shelf 0.05
BP-460 1 265x108x6 gears shelf 0.13
BP-461 1 119x76x18 gears shelf 0.41
BP-462 1 390x165x2 gears shelf 0.03
BP-463 1 420x250x175 gears shelf 16.93
BP-466 1 100x100x52 gears shelf 2.55
BP-467 4 294x60x28 gears shelf 1.07
BP-468 4 322x322x36 gears shelf 3.01
BP-485-L 1 275x180x150 beam shelf 19.02
BP-485-R 1 275x180x150 beam shelf 19.02
BP-488 2 145x120x32 beam shelf 2.06
BP-490 2 198x178x42 beam shelf 0.96
BP-491 2 198x176x42 beam shelf 0.63
BP-492 2 296x265x41 beam shelf 1.55
BP-494 4 448x384x8 beam shelf 8.95
BP-497-L 1 390x320x270 beam shelf 58.7
BP-497-R 1 390x320x270 beam shelf 58.7
BP-499 2 256x98x32 beam shelf 1.53
BP-500 2 83x71x13 beam shelf 0.22
BP-502-L 1 268x53x50 beam shelf 0.54
BP-502-R 1 268x53x50 beam shelf 0.54
BP-503 2 280x60x60 beam shelf 0.93
BP-505 2 441x22x19 beam shelf 0.38
BP-506 2 194x124x22 beam shelf 0.79
BP-509-L 1 428x320x205 beam shelf 22.26
BP-509-R 1 428x320x205 beam shelf 22.26
BP-511 2 310x310x93 fan shelf 3.18
BP-512 2 314x314x238 fan shelf 7.17
BP-513 8 281x281x20 fan shelf 4.33
BP-517 2 260x242x28 fan shelf 0.2
BP-519 20 281x205x199 fan shelf 1.03
BP-520 2 313x205x69 fan shelf 1.06
BP-521 2 448x52x52 fan shelf 2.83
BP-522 2 145x145x88 fan shelf 4.19
BP-526 2 310x310x36 fan shelf 1.57
BP-527 2 301x299x153 fan shelf 15.88
BP-530 36 367x149x101 fan shelf 0.62
BP-531 2 300x299x10 fan shelf 1.83
BP-532 2 310x310x168 fan shelf 2.01
BP-533 2 215x191x110 fan shelf 0.02
BP-535 12 415x244x117 fan shelf 0.19
BP-537 2 360x14x14 fan shelf 0.07
BP-552 16 155x74x35 topframe shelf 1.56
BP-553 16 130x115x100 topframe shelf 3.36
BP-564 2 533x158x55 topframe shelf 0.23
BP-567 16 360x134x30 topframe shelf 0.24
BP-572 2 310x127x26 topframe shelf 0.04
BP-575 8 537x135x135 topframe shelf 0.38
BP-577 16 187x36x36 topframe shelf 1.33
BP-578 4 508x30x30 topframe shelf 1.07
BP-584 8 295x80x80 topframe shelf 12.27
BP-592 8 190x150x104 nose shelf 4.24
BP-598 4 250x135x30 nose shelf 2.72
BP-637 24 60x54x52 shells shelf 0.95
BP-637-F 8 54x44x42 shells shelf 0.59
BP-639 16 480x94x20 shells shelf 1.02
BP-666 16 132x46x40 shells shelf 0.09
BP-667 8 60x30x30 shells shelf 0.15
BP-672 4 216x105x58 fins shelf 1.22
BP-673 2 305x240x54 fins shelf 1.89
BP-674 2 499x240x54 fins shelf 3.32
BP-677 2 561x486x152 fins shelf 4.81
BP-682 2 242x32x20 fins shelf 0.57
BP-684 2 542x272x234 fins shelf 3.13
BP-697 4 120x110x7 covers shelf 0.64
BP-698 2 220x120x83 covers shelf 1.78
BP-699 2 196x18x18 covers shelf 0.39
BP-705 6 435x67x10 covers shelf 0.54
BP-707 4 535x350x10 covers shelf 0.56
BP-712 2 160x125x70 covers shelf 7.32
BP-721 2 120x120x115 lines shelf 3.02
BP-722 2 152x152x101 lines shelf 2.99
BP-723 4 146x136x105 lines shelf 1.05
BP-725 2 500x144x144 lines shelf 20.49
BP-728 2 270x71x58 lines shelf 2.62
BP-730 2 128x100x30 lines shelf 1.52
BP-743-L 1 275x224x162 lines shelf 1.43
BP-743-R 1 275x224x162 lines shelf 1.43
D-10990 2 990x10x10 covers rack 0.61
OR-1008 2 1012x1012x19 nose rack 0.78
OR-1050 2 1053x1053x4 bell rack 0.04
OR-672 2 673x673x4 topframe rack 0.03
OR-884 2 888x888x4 bell rack 0.09
OR-890 2 894x894x4 topframe rack 0.03
OR-898 2 898x898x4 bell rack 0.21
OR-956 4 960x960x4 topframe rack 0.06
BP-108 2 681x590x171 pump rack 19.05
BP-151 2 995x984x329 chamber rack 43.41
BP-157 2 956x956x590 chamber rack 48.53
BP-161 2 1000x1000x30 chamber rack 20.28
BP-162 2 620x620x265 chamber rack 33.62
BP-171 2 690x690x120 chamber rack 7.71
BP-172 4 692x315x32 chamber rack 2.18
BP-177 2 840x840x30 chamber rack 34.45
BP-208 2 1256x505x138 thrust rack 29.15
BP-209 2 1256x505x258 thrust rack 41.97
BP-227 2 792x787x497 thrust rack 0.0
BP-231 4 826x669x570 thrust rack 32.6
BP-255 2 836x836x414 bell rack 19.55
BP-257 2 1089x1089x18 bell rack 22.09
BP-258 2 1099x1099x4 bell rack 2.68
BP-259 24 1261x411x393 bell rack 10.68
BP-260 24 1080x345x26 bell rack 1.91
BP-261 2 948x948x1 bell rack 0.44
BP-262 24 1149x397x356 bell rack 4.87
BP-263 4 1252x787x36 bell rack 4.15
BP-264 4 1392x882x48 bell rack 5.36
BP-265 4 1300x1300x52 bell rack 13.7
BP-266 2 1592x1592x2 bell rack 1.81
BP-271 12 1278x384x366 bell rack 2.7
BP-272 12 1278x461x461 bell rack 4.08
BP-275 12 791x408x84 bell rack 10.11
BP-276 2 874x874x25 bell rack 2.34
BP-301 4 1038x729x48 band rack 1.89
BP-309 4 643x75x12 band rack 1.8
BP-328 1 872x383x12 spine rack 29.18
BP-335 2 1020x193x190 spine rack 29.17
BP-340 2 1700x156x90 spine rack 28.86
BP-342 2 2100x190x12 spine rack 31.56
BP-343 4 1038x190x148 spine rack 16.65
BP-352 2 1027x420x35 spine rack 32.97
BP-355-L 1 690x632x569 spine rack 25.8
BP-355-R 1 690x632x569 spine rack 32.25
BP-358 1 820x430x12 spine rack 11.29
BP-361 1 1748x916x17 spine rack 30.38
BP-372 4 1080x250x16 arms rack 32.12
BP-380 4 1400x86x16 arms rack 20.99
BP-383-L 1 870x470x40 arms rack 85.22
BP-383-R 1 870x470x40 arms rack 85.22
BP-384-L 1 1030x360x40 arms rack 91.35
BP-384-R 1 1030x360x40 arms rack 91.35
BP-392 2 950x180x25 arms rack 33.18
BP-411 2 980x980x14 swivel rack 75.34
BP-418 2 614x372x36 swivel rack 28.52
BP-426 2 980x980x46 swivel rack 29.29
BP-428 2 1000x1000x38 swivel rack 24.09
BP-445 1 1286x50x50 gears rack 19.23
BP-448 1 1215x62x62 gears rack 11.05
BP-455 2 1660x50x50 gears rack 23.52
BP-482 2 774x64x64 beam rack 8.57
BP-484 2 814x97x97 beam rack 16.23
BP-487 2 1722x40x40 beam rack 16.8
BP-493 1 1560x448x8 beam rack 43.46
BP-495-B 1 1560x400x6 beam rack 29.2
BP-495-T 1 1560x400x6 beam rack 29.2
BP-496 1 1560x448x8 beam rack 42.81
BP-536 2 1000x1000x174 fan rack 10.34
BP-551 16 827x60x50 topframe rack 10.04
BP-555 8 690x60x25 topframe rack 2.64
BP-565 2 959x959x38 topframe rack 13.69
BP-566 2 893x893x356 topframe rack 8.93
BP-568 2 978x960x356 topframe rack 15.01
BP-569 2 960x960x14 topframe rack 2.84
BP-574 8 651x569x260 topframe rack 1.3
BP-579 4 668x30x30 topframe rack 1.46
BP-580 8 1640x370x30 topframe rack 4.1
BP-582-L 8 683x287x47 topframe rack 0.97
BP-582-R 8 683x287x47 topframe rack 0.97
BP-583 4 1295x282x25 topframe rack 15.75
BP-585 4 1500x302x265 topframe rack 4.32
BP-586 4 740x265x5 topframe rack 1.89
BP-587 2 1200x1060x660 topframe rack 26.44
BP-588 2 1443x123x48 topframe rack 0.63
BP-594 2 1120x1120x142 nose rack 7.21
BP-595 8 1155x40x40 nose rack 2.84
BP-597 4 640x60x50 nose rack 14.75
BP-599 16 1570x372x25 nose rack 1.45
BP-600 16 1135x22x22 nose rack 1.48
BP-601 2 1120x1120x639 nose rack 10.82
BP-602 2 1068x956x922 nose rack 21.18
BP-603 2 1088x945x612 nose rack 5.66
BP-605 4 1160x140x89 nose rack 20.1
BP-606 4 1120x139x89 nose rack 15.46
BP-607 6 920x130x100 nose rack 19.27
BP-608 2 1054x874x10 nose rack 6.23
BP-609 4 840x109x95 nose rack 9.55
BP-610 4 909x95x38 nose rack 8.85
BP-611 10 950x157x74 nose rack 2.85
BP-612 2 650x48x10 nose rack 0.27
BP-616 2 942x542x429 nose rack 1.32
BP-619 6 1128x150x6 nose rack 2.74
BP-620 2 1582x591x518 nose rack 8.73
BP-621 2 1582x519x496 nose rack 7.34
BP-622-L 2 1129x781x204 nose rack 12.16
BP-622-R 2 1129x781x204 nose rack 12.16
BP-623 2 1480x1179x559 nose rack 35.12
BP-624-L 2 1480x520x35 nose rack 1.46
BP-624-R 2 1480x520x35 nose rack 1.46
BP-625 2 1025x1000x30 nose rack 10.69
BP-626 2 1000x655x482 nose rack 12.8
BP-631 16 952x121x6 shells rack 1.85
BP-635 8 764x115x10 shells rack 1.49
BP-638 16 1715x28x28 shells rack 0.54
BP-640 8 952x103x24 shells rack 3.21
BP-641 2 1745x670x109 shells rack 5.14
BP-641-F-L 2 836x670x116 shells rack 3.22
BP-641-F-R 2 836x670x116 shells rack 3.22
BP-642 2 1496x561x61 shells rack 3.89
BP-642-F-L 2 712x563x75 shells rack 2.03
BP-642-F-R 2 712x563x75 shells rack 2.03
BP-643 2 1786x570x60 shells rack 3.04
BP-644 2 1819x780x112 shells rack 6.41
BP-645 2 1786x729x60 shells rack 3.54
BP-646 2 1819x795x109 shells rack 6.41
BP-647 2 1249x517x81 shells rack 0.71
BP-647-F-L 2 622x517x81 shells rack 0.24
BP-647-F-R 2 622x517x81 shells rack 0.24
BP-648 2 1621x582x28 shells rack 0.96
BP-648-F 4 808x582x28 shells rack 0.72
BP-649 2 1815x213x29 shells rack 0.77
BP-650-F-L 2 1119x316x83 shells rack 2.09
BP-650-F-R 2 1119x316x83 shells rack 2.09
BP-650-L 2 1119x316x83 shells rack 2.09
BP-650-R 2 1119x316x83 shells rack 2.09
BP-651 8 1119x455x436 shells rack 3.15
BP-652-G 2 1850x178x34 shells rack 1.36
BP-652-L 2 1119x522x103 shells rack 3.41
BP-652-R 2 1119x522x103 shells rack 3.41
BP-652-S 2 1795x167x27 shells rack 0.21
BP-652-T 2 1850x178x62 shells rack 4.22
BP-653 2 1119x1050x103 shells rack 4.46
BP-654 8 729x231x188 shells rack 0.99
BP-655-L 4 729x463x356 shells rack 2.72
BP-655-R 4 729x463x356 shells rack 2.72
BP-656 2 889x728x67 shells rack 4.92
BP-656-F-L 2 728x442x67 shells rack 2.38
BP-656-F-R 2 728x442x67 shells rack 2.38
BP-657-L 4 1710x436x24 shells rack 5.45
BP-657-R 4 1710x436x24 shells rack 5.45
BP-658-L 2 639x362x230 shells rack 1.5
BP-658-R 2 639x362x230 shells rack 1.5
BP-659 2 1086x639x34 shells rack 4.56
BP-660-L 2 1060x408x371 shells rack 2.73
BP-660-R 2 1060x408x371 shells rack 2.73
BP-661 2 1111x1060x212 shells rack 6.36
BP-662-L 2 1710x437x376 shells rack 4.78
BP-662-R 2 1710x437x376 shells rack 4.78
BP-663 2 1710x1111x85 shells rack 9.55
BP-664 4 922x182x25 shells rack 1.66
BP-665 20 881x373x28 shells rack 0.2
BP-671 2 1230x220x181 fins rack 9.48
BP-675 2 660x240x54 fins rack 4.08
BP-676 2 2043x561x152 fins rack 7.4
BP-678-B 2 2106x774x49 fins rack 6.84
BP-678-F 2 2106x774x49 fins rack 8.67
BP-691 6 1380x140x12 covers rack 6.01
BP-692 6 1163x140x12 covers rack 5.21
BP-693 2 1254x140x12 covers rack 5.48
BP-694 2 840x140x12 covers rack 3.73
BP-695 2 1373x415x140 covers rack 7.55
BP-696 2 1400x1270x10 covers rack 44.89
BP-704 2 1030x345x28 covers rack 7.93
BP-706 2 1030x42x18 covers rack 0.71
BP-708 2 2020x38x10 covers rack 2.06
BP-709 1 1120x582x85 covers rack 25.17
BP-710 1 2040x560x328 covers rack 13.49
BP-711 1 2040x560x328 covers rack 18.55
BP-732-L 1 949x551x189 lines rack 0.2
BP-732-R 1 949x551x189 lines rack 0.2
BP-736-L 1 1140x935x897 lines rack 13.38
BP-736-R 1 1140x935x897 lines rack 13.38
BP-740-L 1 2136x818x499 lines rack 0.0
BP-740-R 1 2136x818x499 lines rack 0.0
BP-156 2 1008x999x183 chamber crane 78.9
BP-201 2 1380x940x25 thrust crane 62.02
BP-203 4 415x300x300 thrust crane 51.26
BP-212 2 1280x905x45 thrust crane 64.74
BP-251 2 910x910x380 bell crane 73.16
BP-256 2 1112x1112x107 bell crane 60.81
BP-267 2 1644x1644x98 bell crane 69.17
BP-321 1 4680x190x15 spine crane 102.13
BP-322 1 4680x290x20 spine crane 181.73
BP-324-L 1 455x300x210 spine crane 80.12
BP-324-R 1 455x300x210 spine crane 80.12
BP-326 1 4680x290x12 spine crane 108.19
BP-327 1 4280x190x15 spine crane 92.92
BP-329 2 2140x800x20 spine crane 221.22
BP-333 1 1045x860x15 spine crane 101.64
BP-339 2 1700x527x15 spine crane 102.2
BP-341 1 4680x371x12 spine crane 94.05
BP-346-L 1 455x252x210 spine crane 56.44
BP-346-R 1 455x252x210 spine crane 56.44
BP-347 1 4680x371x20 spine crane 163.07
BP-356 1 1106x560x205 spine crane 79.23
BP-357 1 1132x613x72 spine crane 57.81
BP-371-L 1 800x330x240 arms crane 201.95
BP-371-R 1 800x330x240 arms crane 201.95
BP-375-L 1 560x275x250 arms crane 81.08
BP-375-R 1 560x275x250 arms crane 81.08
BP-379 4 1400x320x16 arms crane 57.55
BP-390-L 1 1640x300x30 arms crane 65.81
BP-390-R 1 1640x300x30 arms crane 65.81
BP-400 2 1420x160x160 arms crane 161.15
BP-518 2 1080x1080x360 fan crane 47.24
BP-534 2 1000x1000x230 fan crane 13.45
BP-554 2 1280x925x15 topframe crane 31.97
BP-560 2 1380x940x25 topframe crane 168.64
BP-576 2 1200x1080x58 topframe crane 76.22
BP-591 2 1690x1490x15 nose crane 57.45
BP-596 4 1810x1075x12 nose crane 12.61
BP-617 2 1583x1557x360 nose crane 35.91
BP-618 2 1583x1222x360 nose crane 28.18
"""
# whole.csv in first-page order. Piece and station visit totals include repeated units.
PAGES = {
    'pump': (216, {'bench': 28}),
    'chamber': (318, {'bench': 30}),
    'thrust': (372, {'bench': 6, 'engine_cart': 30}),
    'bell': (400, {'floor': 12, 'mobile_platform': 10, 'crane': 2}),
    'band': (138, {'bench': 10, 'engine': 4}),
    'arms': (212, {'bench': 11, 'rig': 3}),
    'spine': (192, {'rig': 14}),
    'swivel': (136, {'bench': 16, 'rig': 4}),
    'gears': (129, {'rig': 10, 'bench': 2}),
    'beam': (120, {'rig': 5, 'bench': 6}),
    'lines': (84, {'bench': 5, 'rig': 2, 'robot': 2}),
    'covers': (117, {'bench': 7, 'rig': 1, 'robot': 1}),
    'fins': (94, {'bench': 10}),
    'final': (0, {'robot': 11, 'rig': 10}),
    'shells': (606, {'bench': 12, 'trestles': 24}),
    'topframe': (508, {'bench': 10, 'rig': 20}),
    'fan': (310, {'bench': 26}),
    'nose': (352, {'low_stand': 24, 'bench': 4}),
}
# Measured from the finished models by measure_core.py; both windings come off one reel.
pc_sizes=json.loads((HERE/'core-sizes.json').read_text())['measured']
pc_sizes.update({'PC-307':(480,480,100),'PC-309':(480,480,100),'PC-F12X25':(25,24,24),'PC-H8X20':(28,13,13),
                 'PC-F8X16':(16,16,16),'PC-H16X30':(39,24,24),'PC-D12X25':(25,12,12),'H-12030':(42,18,18),
                 'H-12040':(52,18,18),'H-12050':(62,18,18),'W-12':(24,24,3)})
def core_part(k):
    digits=k.split('-')[1]
    n=int(digits) if k.startswith('PC-') and digits.isdigit() else 0
    group='door' if n>=500 else 'heart' if n>=400 else 'coil' if n>=300 else 'shell'
    return ('PC-'+group if n else 'hardware'),tuple(pc_sizes[k])

# Rectangles are x0,x1,z0,z1. Orthogonal heights start on the floor.
def rect(x,z,w,d):
    return (x-w/2,x+w/2,z-d/2,z+d/2)
def box(r,h,y=0):
    return (*r[:2],y,y+h,*r[2:])
def centre(r):
    return ((r[0]+r[1])/2,(r[2]+r[3])/2)
def bounds(rs):
    return tuple(op(r[i] for r in rs) for i,op in enumerate([min,max,min,max]))

gone = {'chest_store','core_store','backpack_store','pauldron_stores','right_arm_store',
        'thigh_plate_stand'} | {k for k in units if k.startswith('head_')}
# Component count, using F6 closed edges with the workshop walkway threshold.
def census(after,parked=True):
    pieces = []
    for k,u in units.items():
        if after and k in gone: continue
        if k==('leg_rig' if parked else 'leg_rig_parked'): continue
        if after and k=='orientation_wreck':
            # Low common tray with two tabs, avoiding the stair foot and post.
            pieces.extend((k,q) for q in wreck)
        if after and k=='parts_hall':
            pieces.append((k,(-12.1,12.2,-depth,-.6)))
        else:
            pieces.extend((k,q) for q in u.rects)
    if after:
        pieces.extend((k,q) for k,(q,h) in new.items())

    if after:pieces.extend(legstock.items())
    parent = list(range(len(pieces)))
    def find(i):
        while i!=parent[i]: i=parent[i]
        return i
    for i,j in combinations(range(len(pieces)),2):
        if Z.gap(pieces[i][1],pieces[j][1])<Z.CLOSED:
            parent[find(i)]=find(j)
    roots=set(map(find,range(len(pieces))))
    tight=set()
    for i,j in combinations(range(len(pieces)),2):
        a,b=find(i),find(j)
        if a!=b and Z.gap(pieces[i][1],pieces[j][1])<Z.WALKWAY-1e-6:
            tight.add(tuple(sorted((a,b))))
    return len(roots),len(tight)
def world():
    # F3 world solids, including posts, lifts and decks. Release the upper wings and rope
    # booms. Bound their parked positions at the two sides and the rear walkway edge.
    fixed = [(k,b) for k,b in F3.solids(tuple(gone)+('left_pauldron_store','right_pauldron_store','arm_park_pedestal')) if k not in gone and
             not k.startswith(('wall_z39','wing_left_20.6/','wing_right_20.6/','rope_boom_rear_'))]
    fixed += [('rear wall',(-14,26,0,25,END,END+.3)),
              ('roof',(-14,26,23.,25.,-8,END)),
              ('open leaf L',(4.8,5.3,20.4,22.4,15.8,24.6)),
              ('open leaf R',(20.7,21.2,20.4,22.4,15.8,24.6)),
              ('stowed booms',(10.4,15.6,21.7,21.9,30.22,30.4))]
    
    fixed += [(k,box(q,h)) for k,(q,h) in new.items()]
    fixed += [('hip rig',box(bounds(units['heavy_module_rig'].rects),2.08)),
              ('hip stocks',box(bounds(units['socket_stands'].rects),1.4)),
              ('upper waist',(10.6,15.4,9.5,12.7,24.8,27.4))]
    return fixed
def load(w,h,d,x=0,y=0,z=0):
    return box(rect(x,z,w,d),h,y)
def sweep(path,loads,skip=(),extra=(),line=True):
    # Exact Minkowski sum for axis-aligned legs. Include the hoist line to the bridge.
    best=(float('inf'),'')
    for a,b in zip(path,path[1:]):
        assert sum(abs(i-j)>1e-6 for i,j in zip(a,b))<=1,(a,b)
        for j,q in enumerate(loads+[load(.18,22.6-min(a[1],b[1]),.18)]):
            hull=tuple(v+(min if i%2==0 else max)(a[i//2],b[i//2]) for i,v in enumerate(q))
            if j==len(loads) and not line: continue
            if j==len(loads): hull=(*hull[:3],22.6,*hull[4:])
            for k,o in fixed+list(extra):
                if k in skip or (j==len(loads) and k=='roof'): continue
                best=min(best,(F3.distance(hull,o),k+(' line' if j==len(loads) else '')))
    return best

def report(name,results):
    g,k=min(results)
    test(name,g>=.1-1e-7,f'{len(results)} paths, {g:.3f} m to {k}')
def via(p,x,y,z,end):
    return [p,(p[0],y,p[2]),(p[0],y,z),(x,y,z),(x,end,z)]

# Sweep even the widest piece at each row limit (conservative common pickup zone).
# Draw with a single world scale per view. Names outside the plan are a key.
ink='#15374a'
paper='#f7f6ef'
dim='#567183'
grey='#d3dee1'
aqua='#50b8a3'
mint='#b6e5d7'
gold='#f2bb55'
salmon='#e38365'
violet='#b6aad9'
white='#ffffff'
def start_svg(w,h,title,subtitle):
    global svg
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
         '<title>'+escape(title)+'</title>']
    block(0,0,w,h,paper,'none')
    note(32,43,title,27,ink,'start',True)
    note(33,71,subtitle,15,dim)
def finish(name):
    (HERE/(name+'.svg')).write_text('\n'.join(svg+['</svg>','']))
def block(x,y,w,h,color,edge=ink,t=.85):
    svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{color}" stroke="{edge}" stroke-width="{t}"/>')
def note(x,y,s,size=13,color=ink,align='start',bold=False):
    svg.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" font-family="Arial" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(s))}</text>')
def line(x,y,u,v,color=dim,t=1):
    svg.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{color}" stroke-width="{t}"/>')
def view(x0,y0,m,xmin,zmin):
    global X,Y,M
    M=m
    X=lambda x:x0+(x-xmin)*m
    Y=lambda z:y0+(z-zmin)*m
def area(q,color,edge=ink,t=.8):
    a,b,c,d=q
    if Y(d)>Y(c):block(X(a),Y(c),(b-a)*M,Y(d)-Y(c),color,edge,t)
def map_label(x,z,s,size=12,col=ink):
    if s in ('A','R','A2','D','H','G','T'):
        block(X(x)-size*.77,Y(z)-size*.61,size*1.54,size*1.22,white,'none')
    note(X(x),Y(z)+size*.33,s,size,col,'middle',True)
def ruler(x,y,m):
    for i in range(5):block(x+i*m,y,m,6,ink if i%2==0 else white)
    note(x+m*5+10,y+8,'5 m',13)
def map_key(x,y,code,title,sub,color):
    block(x,y-16,36,25,color,'none')
    note(x+18,y+2,code,13,ink,'middle',True)
    note(x+47,y+1,title,15,ink,'start',True)
    note(x+47,y+21,sub,13,dim)

qty, size, mass, owner = Counter(), {}, {}, {}
source = defaultdict(dict)
uses = defaultdict(dict)
kind = {}
drums = {'CH-'+str(i) for i in (191,192,193,194,544)}
special = {'CH-'+str(i) for i in (966,629,630,771,795,704,837,755,416)}
def record(book,k,n,dims,groups,mode):
    assert k not in source[book], k
    source[book][k]=int(n)
    qty[k]+=int(n)
    size[k]=tuple(map(max,zip(size.get(k,(0,0,0)),sorted(dims,reverse=True))))
    uses[k][book]=groups.split(',')
    kind.setdefault(k,mode)
    owner.setdefault(k,book)
for book,data in [('chest',CHEST),('pack',PACK)]:
    for line_data in data.splitlines():
        k,n,d,g,mode,*kg=line_data.split()
        record(book,k,n,map(int,d.split('x')),g,mode)
        if kg: mass[k]=float(kg[0])
with (ROOT/'design/torso/core/core-components.csv').open() as file:
    for p in csv.DictReader(file):
        k=p['part_id']
        _,abc=core_part(k)
        group='shell'
        if k.startswith('PC-') and k[3:].isdigit():
            v=int(k[3:])
            group='door' if v>=500 else 'heart' if v>=400 else 'coil' if v>=300 else 'ring' if 240<=v<250 else 'shell'
        record('core',k,p['qty'],size.get(k,abc),group,'core')
# Lower-body quantities are not in the three parts tables.
for k in sorted((source['core'].keys() & source['chest'].keys())|{'W-24','W-36'}):qty[k]+=24
for k in drums:size[k]=(680,680,290)
for book,n,q in [('chest',861,3578),('core',154,770),('pack',663,4304)]:
    t=len(source[book]),sum(source[book].values())
    test(book+' numbers / pieces',t==(n,q),t)
test('two engines',sum(t[0] for t in PAGES.values())==4304 and PAGES['pump'][1]['bench']==28
     and PAGES['thrust'][1]['engine_cart']==30, '28 pump bench and 30 thrust cart pages')
hardware={k for k in source['chest'] if not k.startswith('CH-') or k in special}
shared=hardware & source['core'].keys()
print('hardware',len(hardware),sorted(shared))
cx={s['n']:s['cx'] for s in H['sections']}
# Drawer orientation follows the built bank (width, height, depth).
bins={k:tuple(round(1000*v) for v in H['fasteners']['clear'][k]) for k in ('small','medium','large')}
def fits(k,space):
    # Keep BOTH 15% of the vertical dimension and 15% of the capacity free.
    for p in sorted(set(permutations(size[k]))):
        cap=math.prod((a+3)//(b+3) for a,b in zip(space,p))
        limit=math.prod((a+3)//(b+3) for a,b in zip((space[0],85*space[1]//100,space[2]),p))
        if min(limit,85*cap//100)>=qty[k]: return p
def drawer(k):
    if kind[k] not in ('crane',):
        return next((d for d,abc in bins.items() if fits(k,abc)),None)
draw={k:drawer(k) for k in qty}

# All packing is in integer mm. A sled turned through asin(80 / breadth)
# exposes an 80 mm projection of the broad face. Round its bounds OUT.
def sled(a,b,c):
    if c<80<=b:
        return c+140,a+60,b+ceil(80*c/b)+60
    return c+60,a+60,b+60

def options(k):
    if draw[k]:
        w,h,d=bins[draw[k]]
        return [(w+18,h+20,d+20,1)]
    a,b,c=size[k]
    choices=set()
    # The first two dimensions form the elevation. Copies behind a stop
    # feed forward. For plates expose a full strip on EVERY copy instead.
    for w,h,d in ((a,b,c),(a,c,b)):
        if d+60>600: continue
        if h<80<=b: continue
        n=min(qty[k],600//(d+60))
        if c<80<=b: n=1
        choices.add((w+60,h+60,(d+60)*n,n))
    choices.add((*sled(a,b,c),1))
    return sorted({(x,y,d,n) for w,h,d,n in choices for x,y in ((w,h),(h,w))
                   if d<=600 and y<=2040 and x<=3160})
def best_shape(k):
    return min(options(k),key=lambda o:(o[0]*o[1]*ceil(qty[k]/o[3]),-max(o[:2]),o[0]))
# Each whole run has edge posts. Internally the beams bear on rear uprights
# outside the clear boxes or bridge the entire opening between paired jambs.
def split(space,used):
    x,y,w,h=used
    left=[]
    for a,b,r,t in space:
        if x>=r or y>=t or x+w<=a or y+h<=b:
            left.append((a,b,r,t))
            continue
        if a<x:left.append((a,b,x,t))
        if b<y:left.append((a,b,r,y))
        if r>x+w:left.append((x+w,b,r,t))
        if t>y+h:left.append((a,y+h,r,t))
    return [p for p in left if not any(a<=p[0] and b<=p[1] and r>=p[2] and t>=p[3]
             and (a,b,r,t)!=p for a,b,r,t in left)]

def pack(items,widths,height=2040,mode=0,post=20):
    free=[[(post,0,width-post,height)] for width in widths]
    placed=[]
    score=[lambda w,h:w*h,lambda w,h:max(w,h),lambda w,h:min(w,h)][mode%3]
    for k,count,shapes in sorted(items,key=lambda row:-score(*row[2][0][:2])):
        best=None
        for i,spaces in enumerate(free):
            for x,y,r,t in spaces:
                for w,h,d in shapes:
                    if w+x>r or h+y>t:continue
                    u,v=r-x-w,t-y-h
                    rank=(min(u,v),max(u,v)) if mode<3 else (t-y)*(r-x)-w*h,min(u,v)
                    candidate=rank,i,y,x,w,h,d
                    if best is None or candidate<best:best=candidate
        if best is None:return None
        _,i,y,x,w,h,d=best
        placed.append((k,count,i,x,y,w,h,d))
        free[i]=split(free[i],(x,y,w,h))
    return placed

def items_for(keys):
    items=[]
    for k in sorted(keys):
        w,h,d,n=best_shape(k)
        shapes=[(x,y,z) for x,y,z,q in options(k) if q==n and x*y==w*h]
        count=qty[k] if draw[k] else n
        for j in range(0,qty[k],count):
            items.append((k,min(count,qty[k]-j),shapes))
    return items

def solve(keys):
    items=items_for(keys)
    start=ceil(sum(s[0][0]*s[0][1] for k,q,s in items)/(800*2040))
    for n in range(max(start,1),60):
        spans=[4]*(n//4)+([n%4] if n%4 else [])
        for mode in range(6):
            result=pack(items,[800*b for b in spans],mode=mode)
            if result is not None:return n,spans,result
    raise ValueError(keys)
bell_files={'BP-259','BP-262','BP-271','BP-272'}
hook={k for k in qty if kind[k]=='crane'}
files={k for k in qty if k not in hook and ((size[k][1]>540 and k not in hardware and owner[k]!='core') or not options(k) or k in bell_files or (k.startswith('CH') and uses[k]['chest'][0] in ('sockets','skeleton','base') and size[k][1]>=260) or (k.startswith('BP') and uses[k]['pack'][0] in ('shells','nose','topframe') and size[k][1]>300))}
def family(k):
    book=owner[k]
    groups=uses[k][book]
    if book=='chest' and k in hardware:
        if k in shared:return 'common'
        return 'stand' if set(groups)<=set(('backs','front','top')) else 'hardware'
    return ('r' if book=='core' else book[0])+groups[0]
groups=defaultdict(list)
for k in sorted(qty.keys()-hook-files):groups[family(k)].append(k)

# A home is a single named pickup with one or more feeder slots on its run.
# Each record gives quantity and its non-overlapping envelope (along, up, in).
homes=defaultdict(list)
def place(k,n,name,x,y,w,h,d,z=0):
    homes[k].append((name,n,x,y,z,w,h,d))

# Pin all the short sides and both sets of leg reservations to the JSON.
# An old transverse cabinet turns onto the same aisle when it is opened.
side=29
depth=round(1.05+.8*side+.60,2)
taken={}
def reserve(face,start,n,name):
    assert start>=0 and start+n<=(3 if face.endswith('B') else side)
    for j in range(start,start+n):
        assert (face,j) not in taken,(face,j,name,taken.get((face,j)))
        taken[face,j]=name
numbers={s['id']:s['n'] for s in H['sections']}
pins=[]
for col in H['columns']:
    sec=col['section']
    n=numbers[sec]
    if n==6 or sec in ('core_works','core_shell') or any(f and f.startswith(('BP-','CH-','PC-')) for f in col['families']):continue
    if col['face']=='back':continue
    face=str(n)+col['face'][0].upper()
    j=round((-col['z1']-1.05)/.8)
    width=round((col['z1']-col['z0'])/.8)
    reserve(face,j,width,'lower')
    pins.append((col,face,j))
for face,start,count in [('1B',0,3),('5B',0,3),('4E',8,2)]:
    reserve(face,start,count,'lower')
test('existing stock and knee space',len(taken)==156 and
     all(abs(-c['z1']-1.05-.8*j)<1e-6 and abs(c['x1']-c['x0']-.6)<1e-6
         and all(taken[f,j+i]=='lower' for i in range(round((c['z1']-c['z0'])/.8))) for c,f,j in pins)
     and all(taken['1W',j]=='lower' for j in range(9,17)),len(taken))
aisles=[cx[i]-cx[i+1]-2*.6 for i in range(1,6)]
test('clear between closed fronts',min(aisles)>=2.85-1e-6 and all(s['width']>=2.85 for s in H['sections']),
     f'{min(aisles):.2f} m, 600 mm each side')
bounds_mm={}
posts={}
runs=[]
need=Counter()
def rack(face,j,label,ks,spans=None):
    if spans:
        n=sum(spans)
        slots=pack(items_for(ks),[800*t for t in spans])
    else:n,spans,slots=solve(ks)
    reserve(face,j,n,label)
    need[label]+=n
    runs.append((face,j,n,label,len(ks)))
    edges=[800*(j+sum(spans[:i])) for i in range(len(spans)+1)]
    posts.setdefault(face,set()).update(edges)
    bounds_mm[face]=side*800,2040,600
    for k,q,i,x,y,w,h,d in slots:
        place(k,q,face,x+edges[i],y,w,h,d)
    return j+n
# Keep each code together on a face. Put armour fittings on the east side.
def bank_split():
    keys=groups['hardware']+groups['stand']
    a=sorted(keys,key=lambda k:(k not in groups['stand'] and
        not set(uses[k]['chest']).intersection({'front','top','backs'}),k))
    for cut in range(len(a)-1,0,-1):
        if pack(items_for(a[:cut]),[1600]) and pack(items_for(a[cut:]),[1600]):
            return a[:cut],a[cut:]
east,west=bank_split()
rack('6E',0,'chest',east,[2])
rack('6W',0,'chest',west,[2])
for face,j,blocks in [
    ('2E',4,['rdoor']),('2W',9,['rcoil','rheart']),('3W',9,['rshell rring']),
    ('6W',2,['cbase','cdock','cskeleton','ccage','cfloor cwheels','cbelly']),
    ('6E',2,['cbacks cfront','ctop cneck cmounts','csockets','chatch cintake']),
    ('4W',9,['cseat csticks cdoor cpedals cscreens','plines pcovers','pshells']),
    ('4E',10,['pbeam parms','pthrust','pnose']),
    ('3E',11,['ppump pchamber pband','pswivel pfan pfins','pgears pspine']),
    ('3W',18,['pbell','ptopframe'])]:
    for group in blocks:
        ks=sum((groups[g] for g in group.split()),[])
        j=rack(face,j,owner[ks[0]],ks)
        if '--runs' in sys.argv:print(group,face,round(1.05+.8*(j-runs[-1][2]),2),round(1.05+.8*j,2))
# These four already serve more than one body section in the built end bank.
bank=H['fasteners']
empty=[p for p in bank['drawers'] if p['family'] is None and p['size']=='large']
bounds_mm['bank']=(1200,2100,450)
for k in sorted(shared):
    p=next(p for p in bank['drawers'] if p['family']==k)
    if p['size']!=draw[k]:p=empty.pop(0)
    w,h,d=bins[draw[k]]
    place(k,qty[k],'bank',round(600+1000*p['x']-w/2),round(1000*p['y']-h/2),w,h,d)
need.update(arms=ceil(360/15),head=ceil(150/15))
growth={s:ceil(need[s]*p/100) for s,p in [('arms',30),('head',30),('pack',30),('chest',10)]}
# core_slice.py sets the core's own furniture: its last columns are booked here, and the
# arms take what that leaves.
growth['core']=0
for face,first,end in [('2E',4,8),('2W',9,19),('3W',9,18)]:
    for j in range(first,end):
        if (face,j) not in taken:
            reserve(face,j,1,'core+')
            growth['core']+=1
for face,j,n,label in [('2E',12,17,'arms'),('2W',19,3,'arms'),('2W',22,7,'head'),('2B',0,3,'head'),
                       ('1E',25,4,'arms+'),('1W',25,4,'arms+'),('3B',0,3,'head+'),
                       ('6E',24,5,'chest+'),('6B',0,1,'chest+'),
                       ('4B',0,3,'pack+'),('4E',26,3,'pack+'),('5W',6,3,'pack+'),
                       ('5W',25,4,'pack+'),('5E',25,4,'pack+'),('6B',1,1,'pack+')]:
    reserve(face,j,n,label)
short=need['arms']+growth['arms']-sum(v.startswith('arms') for v in taken.values())
spare=[(f+w,j) for f in '123456' for w in 'EWB' for j in range(3 if w=='B' else side) if (f+w,j) not in taken]
for face,j in spare[:short]:reserve(face,j,1,'arms+')
print('spare columns',len(spare)-short,spare)
total=sum(need.values())+sum(growth.values())
test('columns',all(sum(v in (s,s+'+') for v in taken.values())==n+growth.get(s,0) for s,n in need.items()) and
     162+12*(side-26)<total<=162+12*(side-25),
     (dict(need),growth,total,12*side+18-156,depth))


END=38.85
future_site=(-11.,24.,END,61.6)
lift=rect(-7.4,10.4,3.3,2.6)
track=rect(-7.4,7.3,1.2,3.6)
work=(-11.6,-3.2,5.3,13.)
new={'lift':(lift,1.),'sockets':(rect(-4.12,3.15,1.60,2.8),2.4),
     'armour':((-10.65,-5.35,13.80,15.40),2.9),
     'lead':((-8.65,-3.35,16.4,17.50),2.1),
     'door':(rect(8.38,5.75,.65,3.6),2.05),
     'thigh L':(rect(-10.05,3.15,1.25,2.76),2.96),
     'thigh R':(rect(-8.,3.15,1.25,2.76),2.96),
     'thigh fronts':((20.76,25.08,19.4,20.4),3.),
     'service':((-1.55,4.45,20.00,21.20),2.95),
     'C0':((-11.30,-5.80,24.40,25.70),3.5),
     'rails':((-5.80,-.85,24.40,25.70),.6),
     'C1':((-11.3,4.2,26.65,27.95),3.50),
     'BP picks':((-11.48,4.02,28.85,30.60),2.40),
     'B0':((-11.3,4.2,31.45,33.35),3.20),
     'B1':((-11.3,4.2,34.25,36.15),3.20),
     'beams':((-11.3,4.2,37.05,38.05),3.22),
     'P0':((5.15,23.95,33.65,35.40),4.20),
     'P1':((5.15,23.95,36.30,38.05),4.20)}
wreck=[(-13.77,-11.05,16.78,17.98),(-11.63,-11.43,16.4,18.91),(-13.38,-13.3,18.3,18.82)]
features={k:u.rects for k,u in units.items() if k not in gone and k!='core_rack'}  # 'door' above
features.update({k:[q] for k,(q,h) in new.items()})
features['parts_hall']=[(-12.1,12.2,-depth,-.6)]
def clearance(q,r):
    return max(r[0]-q[1],q[0]-r[1],r[2]-q[3],q[2]-r[3])
tight=[]
for k,(q,h) in new.items():
    for other,rs in features.items():
        if k==other or (k=='thigh fronts' and other=='crane_columns'):continue
        gap=min(Z.gap(q,r) for r in rs)
        if gap<.75-1e-6 and {k,other}!={'rails','C0'}:tight.append((k,other,round(gap,3)))
    for other,r in {**Z.KEEP_CLEAR,**Z.AISLES}.items():
        if clearance(q,r)<-1e-6:tight.append((k,other))
    for other,(r,limit) in Z.CORRIDORS.items():
        if clearance(q,r)<0 and h>limit:tight.append((k,other,h))
test('passages, spawn and corridor',not tight,tight[:10] or '0.75 passages, 3.0 ceiling')
test('lift bay',all(Z.gap(work,r)>0 for k,rs in features.items() if k!='lift' for r in rs),work)
legstock={}
for k,t in layout['crane']['tasks'].items():
    if not t['source_support'].startswith('leg_'):continue
    x,_,z=t['source_pose']['position']
    width,length={'shin':(1.4,4.7),'fork':(1.18,2.),'spar':(.92,3.)}[k.replace('right_','')]
    legstock[k]=rect(x,z-.4+length/2,width,length)
test('leg ground places',len(legstock)==6 and all(clearance(q,r)>=.10-1e-6
     for q in legstock.values() for r in [*wreck,*(v[0] for v in new.values())]),len(legstock))
for parked in [True,False]:
    a,b,*_=census(True,parked)
    test('groups and gaps '+('parked' if parked else 'working'),a<=85 and b<=25,(a,b))
fixed=world()
# Floor stock stands on pull-down carriages with individual stops. There
# is only one row in depth. The broad face is turned toward the picker.
for bed in ('C0','C1','P0','P1','beams','BP picks','rails'):
    (a,b,c,e),h=new[bed]
    bounds_mm[bed]=round((b-a)*1000),round(h*1000)-100,round((e-c)*1000)
for bed in ('C0','C1','P0','P1'):
    keys=[k for k in sorted(files) if owner[k][0].upper()==bed[0] and
          ((family(k) in ('pshells','pnose','ptopframe','pfins','cfront'))==(bed in ('C0','P1')))]
    width,height,_=bounds_mm[bed]
    result=pack([(k,1,[sled(*size[k])]) for k in keys for i in range(qty[k])],[width],height)
    for k,q,i,x,y,w,h,d in result:place(k,q,bed,x,y,w,h,d)
    print(bed,len(keys),'numbers',len(result),'pieces')
crane_stock=[]
for bed in ('beams','BP picks','rails'):
    along=20
    for k in sorted(hook):
        a,b,c=size[k]
        if bed!=('beams' if owner[k]=='chest' else 'rails' if a>4000 else 'BP picks'):continue
        for j in range(qty[k]):
            if bed=='rails':
                # Long channels on edge, running across the bed.
                place(k,1,bed,75,0,a+60,b+60,c+140,along)
                along+=c+140
            else:
                w,h,d=sled(a,b,c)
                w=max(w,c+(140 if bed=='beams' else 80))
                place(k,1,bed,along,0,w,h,d)
                along+=w
            crane_stock.append((k,homes[k][-1]))
    print(bed,'used mm',along)
def overlap(p,q):
    return all(a+d>b and b+e>a for a,b,d,e in zip(p[2:5],q[2:5],p[5:],q[5:]))
bad=[]
cells=defaultdict(list)
for k,places in homes.items():
    for p in places:
        face,n,x,y,z,w,h,d=p
        limits=bounds_mm[face]
        if min(x,y,z)<0 or any(t>cap for t,cap in zip((x+w,y+h,z+d),limits)):
            bad.append((k,'bounds',p))
        if any(x<post+20 and x+w>post-20 for post in posts.get(face,())):bad.append((k,'post'))
        if draw[k]:
            abc=bins[draw[k]]
            valid=fits(k,abc) and all(a<=b for a,b in zip(abc,(w,h,d)))
        elif face=='rails':
            valid=all(a+60<=b for a,b in zip(size[k],(w,h,d)))
        elif face in posts:
            valid=any((w,h,d)==(u,v,t) and n<=count for u,v,t,count in options(k))
        else:valid=all(a<=b for a,b in zip(sled(*size[k]),(w,h,d)))
        if not valid:bad.append((k,'fit'))
        if any(overlap(p,other) for other in cells[face]):bad.append((k,'overlap'))
        cells[face].append(p)
test('one pickup run per number, every copy',set(qty)==set(homes) and all(
    sum(p[1] for p in ps)==qty[k] and len({p[0] for p in ps})==1 for k,ps in homes.items()),
    (len(homes),sum(qty.values()),len(crane_stock)))
test('post, fit, separation, exposure and headroom',not bad,bad[:4] or
     f'{sum(map(len,cells.values()))} cells, 30 mm each side, 80 mm reveal, 3 mm / 15%')
for s in source:
    print(s,dict(Counter(draw[k] or ('hook' if k in hook else 'floor' if k in files else 'slot')
                         for k in homes if owner[k]==s)))


# Audit existing jobs before removing sources. Test straight (including
# diagonal) runs against expanded boxes by intersecting parameter intervals.
tasks=layout['crane']['tasks']
rides=layout['crane']['ride']['routes']
def transform(p,angles):
    x,y,z=p
    for axis,t in enumerate(angles):
        c=round(math.cos(math.radians(t)),10)
        s=round(math.sin(math.radians(t)),10)
        if axis==0:y,z=c*y-s*z,s*y+c*z
        if axis==1:x,z=c*x+s*z,c*z-s*x
        if axis==2:x,y=c*x-s*y,s*x+c*y
    return x,y,z
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def hits(a,b,q,r,pad=.10):
    lo,hi=0.,1.
    for i in range(3):
        left=r[2*i]-q[2*i+1]-pad+1e-7
        right=r[2*i+1]-q[2*i]+pad-1e-7
        if abs(a[i]-b[i])<1e-8:
            if not left<=a[i]<=right:return False
        else:
            u,v=[(x-a[i])/(b[i]-a[i]) for x in (left,right)]
            lo=max(lo,min(u,v))
            hi=min(hi,max(u,v))
    return lo<=hi
retired={'core','core_store','chest','chest_store','backpack','backpack_store',
         'left_pauldron','right_pauldron','right_arm_store'}|{k for k in tasks if k.startswith('head_')}
thigh={'inner_cheek','outer_cheek','rear_inner_plate','rear_outer_plate'}
def old_checks():
    issues=set()
    replaced=set()
    count=legs=contacts=0
    for k,t in tasks.items():
        start=t['source_pose']
        route=t['route_positions']
        assert route[0]==start['position']
        bearing=[transform(p,start['rotation_degrees']) for p in t.get('rack_contacts',[])]
        contacts+=len(bearing)
        legs+=len(route)-1
        source=k.replace('right_','')
        # Bound long stock from the root out beyond the last contact.
        q={'shin':load(1.40,1.55,4.70,y=-.8,z=1.95),
           'fork':load(1.18,1.4,2.,y=-.7,z=.72),
           'spar':load(.92,1.30,3.00,y=-.65,z=1.2)}.get(source,load(.60,.60,.60,y=-.30))
        if source in ('shin','fork','spar'):count+=1
        for dx,dz,own in ([(-1.92,-6.21,'thigh L'),(.13,-6.21,'thigh R')] if k in thigh else [(0,0,'')]):
            path=[plus(p,(dx,0,dz)) if i<=1 else p for i,p in enumerate(route)]
            ride=rides.get(k)
            shapes=[q]+[load(.12,.12,.12,x,y-.06,z) for x,y,z in bearing]
            if ride:
                x,_,z=[m*ride['offset'] for m in ride['side']]
                if k in thigh:x,z=0,-2.5
                shapes.append(load(1.2,2.05,1.2,x,ride['deck_y'],z))
            for key,(r,h) in new.items():
                if key==own:continue
                solid=box(r,h)
                conflict=any(hits(a,b,shape,solid) for shape in shapes for a,b in zip(path,path[1:]))
                for v in bearing:
                    x,y,z=plus(v,path[0])
                    conflict|=hits((x,0,z),(x,y,z),load(.18,.1,.18),solid)
                if conflict:
                    (replaced if k in retired else issues).add((k,key))
    if '--runs' in sys.argv:print('retire before installing',sorted(replaced))
    test('task picks / contacts / segments / leg members',count==6 and not issues and
         not any(obj=='door' and k not in ('core_store','core') for k,obj in replaced),
         (len(tasks),contacts,legs,count,sorted(issues),len(replaced)))
old_checks()

# Clamp the ride at the boarding sill until the suspension is taut. Split
# every vertical segment at that height for an exact piecewise box sweep.
def deck(path,x,z,drop=1.72,w=1.2,d=1.2,skip=(),extra=()):
    p=[(a,max(.10,b-drop),c) for a,b,c in path]
    return sweep(p,[load(w,2.05,d,x,0,z)],skip,extra,False)
seat=W['robot']['chest_seat']
mounted=('back of chest',(10.01,15.99,12.70,17.02,23.70,27.50))
chestpath=[(-7.4,1.2,10.4),(-7.4,13.1,10.4),(13,13.1,10.4),(13,13.1,26),seat]
report('chest',[sweep(chestpath,[load(5.98,4.32,3.8,z=-.4)],('lift','upper waist')),
                deck(chestpath,3.95,0,2.30)])
corepath=[(3.25,1.3,13.255),(3.25,1.44,13.255),(3.25,18,13.255),
          (13,18,13.255),(13,18,28.8),(13,13.35,28.8),(13,13.35,28.455)]
core_ride=deck(corepath,3.95,-2.15,extra=[mounted])
test('core deck clearance',core_ride[0]>=.20,core_ride)
coreload=[load(.94,.94,1.81,y=-.47),load(1.2,.4,1.6,y=.58)]
# The last approach runs up to the dock it then slides into, so the chest's whole box ends before it.
report('core',[sweep(corepath[:-1],coreload,('hip rig',),[mounted]),
               sweep(corepath[-2:],coreload),core_ride])
# The core's slide into the chest and the yoke's way home: core_slice.py.
bellpath=[(3.25,2.3,13),(3.25,17.2,13),(13,17.2,13),(13,17.2,29.25),(13,10.97,29.25)]
framepath=[(3.25,2.3,13),(3.25,17.2,13),(13,17.2,13),(13,17.2,28.5),
           (13,12.1,28.5),(13,12.1,28.46)]
old_bell=deck(bellpath,-3.55,0,extra=[mounted])
print('retired bell deck',round(old_bell[0],3),old_bell[1])
report('bells',[sweep(bellpath,[load(4.41,2.87,1.73)],('gantry_arm_l','gantry_arm_r'),[mounted]),
                deck(bellpath,-3.85,-2.25,extra=[mounted])])
report('frame',[sweep(framepath,[load(5.98,3.04,1.71)],(),[mounted]),
                deck(framepath[:2]+[(3.25,17.2,8.55)],-4.4,4.1,w=2.4,d=4.3),
                deck(framepath[1:],-4.4,-.35,w=2.4,d=4.3,extra=[mounted])])
radius=hypot(4.3,1.8)
yaw=hypot(1.9,1.8)
high=20.40-.08-4.28
for hand,x in [('R',4.55),('L',1.95)]:
    other=[('waiting top',load(1.9,1.8,4.3,1.95,2.3,13))] if hand=='R' else []
    pivot=load(1.9,radius,2*radius,x,2.3,10.85)
    rotate=load(yaw,4.3,yaw,x,2.3,13)
    report('tip '+hand,[min((F3.distance(b,o),k) for b in (pivot,rotate) for k,o in fixed+other)])
    path=[(x,2.3,13),(x,high,13),(8.6,high,13),(8.6,high,29.7 if hand=='R' else 27.8)]
    if hand=='R':path.extend([(14.9,high,29.7),(14.9,high,29.45),(15.4,high,29.45),
                              (15.4,high,28.2),(15.7,high,28.2)])
    else:path.append((10.3,high,27.8))
    u,y,z=path[-1]
    path.extend([(u,y,27.8),(u,y-.41,27.8)])
    report('top '+hand,[sweep(path,[load(2.59,4.24,2.)]),
                        sweep(path[:4],[load(2.59,4.24,2.)],(),[mounted])])
    # Stay on the left as the trolley runs across. The rider's deck
    # remains 3.50 forward after clearing the socket stands.
    rider=[(x,2.3,10.35),(x,high,10.35),(x,high,9.50)]
    rider.extend((8.6,b,c-3.5) for a,b,c in path[2:])
    report('top deck '+hand,[deck(rider,0,0,extra=[mounted])])


# Side lanes for local hoists. Finished groups have separate positions,
# so an empty return never depends on hiding the raw pieces.
shapes=dict(engine=(1.2,2.4,1.2),fan=(1.25,1.25,1.2),fin=(.55,2.3,1.1),
            shell=(.8,2.,1.8),cover=(.65,2.,1.25),nose=(1.7,2.2,1.9),
            bells=(4.41,2.87,1.73))
ready=[]
for bed,items in [('B0',['engine','fan','fin','cover','nose']*2),('B1',['shell']*8+['bells'])]:
    (a,b,c,e),height=new[bed]
    x=a
    for k in items:
        w,h,d=shapes[k]
        assert d<=e-c+1e-6 and h+.15<=height
        ready.append((bed,k,x+.1+w/2,(c+e)/2))
        x+=w+.2
    test('two engine sets '+bed,b-x>=2.7,f'{x-a:.2f} used, {b-x:.2f} m work end')
test('mass ledger',len(mass)==663 and len(ready)==19 and max(mass.values())<250,
     f'{sum(mass[k]*source["pack"][k] for k in mass):.2f} kg loose, {max(mass.values())} kg largest')
def pickup_pos(p):
    face,n,x,y,z,w,h,d=p
    if face in posts:
        return (cx[int(face[0])]+(1.425 if face[-1]=='E' else -1.425),
                .06+(y+h/2)/1000,-1.05-(x+w/2)/1000)
    if face=='bank':return (bank['x0']+(x+w/2)/1000,(y+h/2)/1000,bank['z1'])
    a,b,c,e=new[face][0]
    return (a+(x+w/2)/1000,.10+(y+h/2)/1000,c+(z+d/2)/1000 if face=='rails' else (c+e)/2)
if '--homes' in sys.argv:
    for k in sorted(homes):
        for p in homes[k]:
            print(k,p[1],p[0],'xyz',*(round(v,4) for v in pickup_pos(p)),
                  'cell mm',*p[5:],'part mm',*size[k],draw[k] or 'stop')

def feed(bed,x,z,base,dims,pack):
    # Bed hoists take the first stroke. The ride joins at 7 m. Use the
    # central west lane to stay out of the tall lift at the aisle corner.
    tx,tz,ty=(3.25,13.,2.30) if pack else (-7.4,10.4,1.2)
    path=[(x,base,z),(x,7,z),(-6.,7,z),(-6.,7,tz),(tx,7,tz),(tx,ty,tz)]
    load_gap=sweep(path,[load(*dims)],(bed,'hip rig' if pack else 'lift'))
    # Carry the deck towards the hall on the stock leg, extend sideways
    # in the west lane, then lower beside the receiving fixture.
    off=3.85 if pack else 2.4
    dz=-2.25 if pack else 0
    board=[(x,7,z-2.4),(-6.,7,z-2.4),(-6.,7,tz-2.4),
           (-6.+off,7,tz-2.4),(-6.+off,7,tz+dz),(tx+off,7,tz+dz),(tx+off,ty,tz+dz)]
    return min(load_gap,deck(board,0,0))
stock_results=defaultdict(list)
for k,p in crane_stock:
    x,y,z=pickup_pos(p)
    w,h,d=[(v-.0)/1000-.06 for v in p[5:]]
    stock_results[p[0]].append(feed(p[0],x,z,.13,(w,h,d),owner[k]=='pack'))
for bed,k,x,z in ready:
    stock_results[bed].append(feed(bed,x,z,.15,shapes[k],True))
for bed,results in sorted(stock_results.items()):report(bed,results)
for k,w,h,d in [('sockets',1.5,2.4,1.6),('armour',3.8,1.50,.3)]:
    x,z=centre(new[k][0])
    route=via((x,.14,z),-7.4,6.,10.4,1.20)
    report(k,[sweep(route,[load(w,h,d)],(k,'lift')),deck(route[1:],2.8,0)])
# Component-local relief is still a design target, separate from room geometry.
for name,gap,add in [('corner',.08,.04),('waist',.09,.03),('chest',.21,0)]:
    test('local target '+name,gap+add>=.10,f'{gap:.2f} + {add:.2f} m')


# Return walks. Use a 750 mm strip, a 450 mm reach at the closed face,
# and one centreline turn at the aisle mouth. Paths end at a working edge.
station={'base':'lift','skeleton':'lift','dock':'dock','backs':'stand','front':'stand','top':'stand',
         'cage':'track','floor':'track','wheels':'track','shell':'rig','coil':'1','heart':'2','ring':'3'}
bp_stations={'bench':'S','engine_cart':'cart','engine':'cart','low_stand':'nose',
             'trestles':'trestles','rig':'rig','floor':'bell','mobile_platform':'bell',
             'robot':'robot','crane':'bell'}
def destination(book,g):
    if book=='pack':return bp_stations[max(PAGES[g][1],key=PAGES[g][1].get)]
    if g=='door' and book=='core':return '4'
    return station.get(g,'S')
def path_to(n,d):
    x=cx[n] if n else 4.10
    path=[(x,.25)]
    if d in ('1','2','3','4'):
        u=21.9 if d in ('1','4') else 19.3
        return path+[(x,.75)]+([(17.4,.75),(17.4,3.05),(u,3.05)] if d in ('1','2') else [(u,.75),(u,.85)])
    if d=='S':return path+[(-4.12,.25),(-4.12,1.25)]
    if d=='track':
        if n==6:return path+[(-9.025,.25),(-9.025,6.60),(-8.45,6.60)]
        return path+[(-6.025,.25),(-6.025,6.60)]
    if d in ('lift','dock','stand'):
        if n==6:
            path+=[(-11.12,.25)]
            return path+{'lift':[(-11.12,9.40)],'dock':[(-11.12,12.85),(-8.50,12.85)],
                         'stand':[(-11.12,13.38),(-10.25,13.38)]}[d]
        path+=[(-6.025,.25),(-6.025,5.10),(-3.85,5.10)]
        return path+{'lift':[(-3.85,9.40)],'dock':[(-3.85,12.85),(-5.40,12.85)],
                     'stand':[(-3.85,13.38),(-5.55,13.38)]}[d]
    if d=='rig':
        u=2.325 if x<3.25 else 4.45
        return path+[(u,.25),(u,6.1),(3.25,6.1),(3.25,10.5)]
    if d=='cassette':return path+[(12.65,.25),(12.65,-4.)]
    path+=[(-2.65,.25),(-2.65,17.44)]
    if d in ('service','trestles','nose','bell','cart'):
        return path+[({'trestles':-1.,'nose':2.9,'bell':.95,'cart':-.65,'service':1.45}[d],17.44)]
    return path+[(-2.65,21.7),(8.2,21.7)]
def walk(n,d):
    path=path_to(n,d)
    obstacles=[(k,r) for k,rs in features.items() if k!='parts_hall' for r in rs]
    if d in ('lift','stand','dock'):obstacles.append(('chest',rect(-7.4,10.4,5.98,3.8)))
    length=0.
    for (x,z),(u,v) in zip(path,path[1:]):
        assert x==u or z==v
        rect0=min(x,u),max(x,u),min(z,v),max(z,v)
        near=min((Z.gap(rect0,r),k) for k,r in obstacles)
        if near[0]<.375-1e-6:blocked.add((d,near[1],round(near[0],3)))
        length+=hypot(x-u,z-v)
    return length
blocked=set()
cache={}
def trip(p,d):
    x,y,z=pickup_pos(p)
    n=0 if p[0]=='bank' else int(p[0][0])
    if (n,d) not in cache:cache[n,d]=walk(n,d)
    approach=abs(x-4.10)+.4 if not n else (.975+.25-z)
    if n==6 and d in ('lift','dock','track','stand'):
        # A straight diagonal inside the unobstructed 2.85 m opening.
        u,v=path_to(n,d)[1]
        start=x+(.45 if p[0].endswith('W') else -.45)
        assert all(abs(t-cx[6])<=1.425-.375+1e-6 for t in (start,u))
        approach=hypot(start-u,v-z)-abs(cx[6]-u)
    return 2*(cache[n,d]+approach)
walks=defaultdict(list)
tools_walk=defaultdict(list)
for k in sorted(homes):
    if k in files|hook:continue
    for book,gs in uses[k].items():
        for g in gs:
            d=destination(book,g)
            length=max(trip(p,d) for p in homes[k])
            if k in hardware and book=='chest':
                tools_walk['bank' if k in shared else 'local',d].append(length)
            elif owner[k]==book or book!='chest':walks[book,g,d].append(length)
for label,d,i in [('arms','cassette',2),('head','rig',2)]:
    for (f,j),section in taken.items():
        if section!=label:continue
        if f.endswith('B'):v=2*(walk(i,d)+depth-.35)
        else:v=trip((f,1,j*800,0,0,800,100,200),d)
        walks[label,label,d].append(v)
test('walk strips',not blocked,sorted(blocked) or len(cache))
for label,data in [('rack',walks),('hardware',tools_walk)]:
    for key,v in sorted(data.items()):print(label,*key,round(max(v),2))
local={d:max(v) for (area,d),v in tools_walk.items() if area=='local'}
test('chest hardware',len(hardware)==134 and len(shared)==4 and
     all(homes[k][0][0].startswith('6') and homes[k][0][2]+homes[k][0][5]<=1600 for k in hardware-shared)
     and all(local[d]<old for d,old in [('lift',26),('dock',38),('track',22),('stand',37)]),
     {k:round(v,2) for k,v in local.items()})


# Draw directly from the addresses and collision boxes. No timestamps,
# system font measurement, random packing order or external resources.
blue='#80b5d5'
olive='#c6cc82'
pink='#f0ada0'
palette={'chest':gold,'core':aqua,'pack':violet,'arms':blue,'head':olive,'lower':grey}
# Measure service positions only after the structural stock has left.
furniture=[rect(-.65,18.86,1.40,1.40),rect(.95,18.86,1.75,1.75),
           rect(2.90,18.86,1.90,1.90),rect(-1.,18.86,1.0,1.8)]
test('service stands in turn',all(all(Z.gap(r,q)>=.75-1e-6 for name,rs in features.items()
    if name!='service' for q in rs) and r[3]<new['service'][0][2] for r in furniture),
    'cart, turntable, four-post stand, trestles')
glass=units['bench_2'].rects
bench_gap=bounds(glass)[2]-bounds(units['bench_3'].rects)[3]
test('glass insertion',bench_gap>=.85,round(bench_gap,2))
test('bank use',all(any(d['size']==draw[k] and abs(d['x']+4.10-pickup_pos(homes[k][0])[0])<.001
     and abs(d['y']-pickup_pos(homes[k][0])[1])<.001 for d in bank['drawers']) for k in shared),
     'two original, two enlarged')
def machine_colour(k):
    if k in ('beams','C0','C1','lead','armour','sockets','lift'):return gold
    if k in ('B0','B1','P0','P1','BP picks','rails','service'):return violet
    if k in ('door','heavy_module_rig'):return aqua
    return grey
def existing(after,crop=False):
    global Y
    if crop:
        raw_y=Y
        Y=lambda z:raw_y(max(-1,z))
    # The outline follows the original stepped walls and the hall extensions.
    area((-13.85,25.85,-8.85,38.85),white)
    for x0,x1,d in ([(-12.1,12.2,depth)] if after else
                    [(v['x0'],v['x1'],-v['z0']) for v in H['deep']]):
        area((x0,x1,-d,-8.85),white)
    for r in Z.AISLES.values():area(r,'#e7f2f2','none')
    for k,u in units.items():
        if k in ('parts_hall','leg_rig') or after and k in gone:continue
        color=salmon if k in gone else machine_colour(k)
        if k=='hip_galleries':color=mint
        if k.startswith('bench_'):color=blue
        for q in u.rects:area(q,color,dim,.4)
    for q in legstock.values():area(q,blue,ink,.65)
    if after:
        for q in wreck:area(q,grey,dim,.4)
        area(work,'#fff6dc',gold,1.3)
        area(track,mint)
        for k,(q,h) in new.items():area(q,machine_colour(k))
        for bed,part,x,z in ready:
            w,h,d=shapes[part]
            area(rect(x,z,w,d),'#dfd8ef',dim,.5)
        for (k,p) in crane_stock:
            x,_,z=pickup_pos(p)
            area(rect(x,z,(p[5]-30)/1000,(p[7]-30)/1000),paper,dim,.5)
    area(Z.KEEP_CLEAR['hangar_spawn'],'none',salmon,1.3)

def hall(after):
    if not after:
        for c in H['columns']:
            r=tuple(c[f] for f in ('x0','x1','z0','z1'))
            color=grey if any(c['families']) else white
            if c['section']=='head':color=pink
            area(r,color,dim,.5)
    else:
        for n in range(1,7):
            for f in 'EWB':
                for j in range(3 if f=='B' else side):
                    run=taken.get((str(n)+f,j),'')
                    col=palette.get(run.rstrip('+'),white)
                    if f=='B':
                        a=cx[n]-1.20+j*.8
                        q=a,a+.8,-depth,.6-depth
                    else:
                        a=cx[n]+(1.425 if f=='E' else -2.025)
                        q=a,a+.6,-1.85-j*.8,-1.05-j*.8
                    area(q,col,dim,.35)
                    if run.endswith('+'):area(rect(*centre(q),.30,.30),white,'none')
    for end in H['end_bays']+[bank]:
        area(tuple(end[k] for k in ('x0','x1','z0','z1')),aqua if end==bank else grey)
    for n,x in sorted(cx.items()):map_label(x,-2.2,n,15)
    map_label(14.1,-4.1,'A',14)
def floor(after):
    top=26 if after else 23
    m=13 if after else 14
    start_svg(1150,1270 if after else 1010,
          '02   /   Upper body workshop' if after else '01   /   Workshop today',
          'Metres   ·   East is right. The robot faces the shelves. All stock has a place from entry.' if after
          else 'The three extensions, leg pickup positions and shared drawers are already here.')
    view(36,104,m,-14,-top)
    existing(after)
    hall(after)
    for x,z,txt in [(3.25,13,'R'),(21.8,14,'L'),(13,31.8,'G'),(20.6,3.05,'1–4'),
                    (13,25.8,'Robot'),(-6.9,23.65,'Leg stock')]:
        map_label(x,z,txt,12)
    if after:
        for k,t in [('sockets','S'),('lift','C'),('armour','Clamps'),('lead','Leads'),
                    ('service','Service'),('C0','C0'),('C1','C1'),('P0','P0'),('P1','P1')]:
            map_label(*centre(new[k][0]),t,11)
        for i,z in enumerate([32.4,35.2]):map_label(2.8,z,'B'+str(i),11)
        for z,t in [(29.72,'BP'),(37.55,'CH')]:map_label(-12.55,z,t,10)
        map_label(8.38,5.75,'D',11)
        a,b,c,d=future_site
        svg.append(f'<rect x="{X(a)}" y="{Y(c)}" width="{(b-a)*m}" height="{(d-c)*m}" stroke="{dim}" stroke-dasharray="6 6" fill="none"/>')
        map_label(6.5,48.7,'Future armour only',18,dim)
        map_label(6.5,51.,'No extension built here',14,dim)
    else:
        for k,t in [('core_store','D'),('chest_store','C'),('backpack_store','B'),('right_arm_store','A2'),
                    ('thigh_plate_stand','T'),('head_top_store','H')]:
            map_label(*centre(bounds(units[k].rects)),t,12)
    x=607
    ruler(x,116,m)
    note(x+174,123,'x → East     /     z ↓ Gantry',14,dim)
    rows=[('1–6','Parts hall','Each aisle has 2.85 m clear between closed fronts.',grey),
          ('A','Arm cassette','The cassette stays beside the hall.',grey),
          ('1–4','Workbenches','Stands and long holds only, no nests.',blue),
          ('R','Heavy module rig','The hip, core and boosters use it in turn.',aqua),
          ('L','Leg parking','The six blue leg members stay on the west floor.',blue),
          ('G','Gantry','Keep the two lifts, towers and access lanes.',grey)]
    if after:
        rows+=[('C','Chest lift','Keep 8.4 × 7.7 m clear around the pit and flush track.',gold),
               ('S','Socket stand','A folding bench faces the hall, clear of spawn.',gold),
               ('D','Core waiting rack','Every finished piece of the core has its place here.',aqua),
               ('CH','Chest beams','C0 and C1 take large hand pieces. CH takes 45 lifts.',gold),
               ('BP','Booster pieces','The six long channels lie beside C0.',violet),
               ('B','Finished groups','Two rows, with work positions at their east ends.',violet),
               ('P','Large booster parts','P0 and P1 face the aisles behind the gantry.',violet)]
    else:
        rows+=[('T','Thigh plates','Their stand moves forward to clear the chest bay.',salmon),
               ('H','Head and shoulder stores','Remove the finished deliveries as loose parts arrive.',salmon),
               ('A2','Right arm delivery','Remove the finished delivery with the arm build.',salmon),
               ('C','Chest delivery','The new beam row replaces the ready chest.',salmon),
               ('D','Core delivery','Remove this stand in the first new slice.',salmon),
               ('B','Backpack delivery','Replace with loose parts and separate supports.',salmon)]
    for i,row in enumerate(rows):map_key(x,172+i*57,*row)
    y=172+len(rows)*57+8
    if after:
        note(x,y,'206 of 210 upper body columns',18,ink,'start',True)
        for i,(k,title) in enumerate([('chest','Chest'),('core','Core'),('pack','Boosters'),('arms','Arms'),('head','Head'),('lower','Lower body')]):
            u=x+(i%2)*224
            v=y+28+34*(i//2)
            block(u,v,17,17,palette[k])
            note(u+28,v+14,title+'   '+str(need.get(k,156))+(f' + {growth[k]}' if k in growth else ''),14)
        note(x,y+155,'A white centre marks growth space. Four pitches stay open.',14,dim)
        note(x,y+184,'Only the parts hall grows, by 3.20 m beyond the deep aisles.',14,dim)
    else:
        note(x,y,'Red marks retiring or moved stock.',15,ink,'start',True)
        note(x,y+28,'Outlined racks include leg and knee reservations.',14,dim)
    finish('after' if after else 'before')


def section():
    start_svg(1240,955,'03   /   Pickup faces and clearances',
          'Each panel has its own scale. Dimensions are metres unless marked mm.')
    def elevation(f,j,n,x,y,m):
        block(x,y-2.10*m,n*.8*m,2.10*m,grey)
        for k in sorted(homes):
            for face,q,u,v,_,w,h,d in homes[k]:
                if face!=f or u<j*800 or u>=(j+n)*800:continue
                colour={'small':aqua,'medium':blue,'large':violet}.get(draw[k],gold)
                block(x+(u-j*800)*m/1000,y-(v+h+60)*m/1000,w*m/1000,h*m/1000,colour,ink,.6)
        for i in sorted(posts[f]):
            if j*800<=i<=(j+n)*800:
                block(x+(i-j*800-20)*m/1000,y-2.10*m,.04*m,2.10*m,ink)
    note(38,122,'6E   /   Chest hardware',18,ink,'start',True)
    note(428,122,'3W   /   Core shell and ring',18,ink,'start',True)
    elevation('6E',0,2,42,479,150)
    elevation('3W',9,9,431,479,102)
    note(42,508,'1.60 wide   ·   2.10 high',14,dim)
    note(431,508,'7.20 along the aisle   ·   Posts at 0, 3.2, 6.4 and 7.2',14,dim)
    for i,(s,c) in enumerate([('Small',aqua),('Medium',blue),('Large',violet),('Individual slots',gold)]):
        x=431+i*164
        block(x,165,18,18,c)
        note(x+26,179,s,14)
    note(431,217,'The posts take 20 mm from each side of a bay. Long channels span clear openings.',15,dim)
    line(38,548,1198,548)
    note(40,593,'Aisle section   /   Closed',18,ink,'start',True)
    view(43,625,80,0,0)
    area((0,4.05,0,3.4),white)
    area((0,.6,1.30,3.40),mint)
    area((3.45,4.05,1.30,3.40),mint)
    area((0,4.05,0,.2),grey)
    map_label(2.025,1.,'3.20 opening')
    line(X(.60),Y(2.55),X(3.45),Y(2.55))
    map_label(2.025,2.34,'2.85 clear',14)
    for x in (.3,3.75):map_label(x,3.05,'0.60',12)
    note(429,593,'Lift section   /   Front to rear',18,ink,'start',True)
    view(434,630,82,5.2,0)
    area((5.30,13.,0,3.5),white)
    area((9.1,11.7,0,3.5),grey)
    area((5.5,9.1,0,.1),aqua)
    area((9.15,11.65,.05,.5),gold)
    for z in (9.6,11.2):area((z-.12,z+.12,.5,3.5),dim)
    map_label(7.3,.53,'3.60 flush track',14)
    map_label(10.4,1.25,'2.60 pit',14)
    map_label(10.4,1.65,'3.50 deep',14)
    map_label(7.2,2.65,'3.30 across the opening',14,dim)
    map_label(7.2,3.02,'The cover slides shut.',14,dim)
    finish('section')

def stages():
    start_svg(1420,815,'04   /   Assembly floor',
          'The build order is chest, core, boosters. The core work area can be implemented independently.')
    for i,(name,title,body) in enumerate([
        ('Chest','Lower the head into the pit.','The four clamps hold plates while they are screwed.'),
        ('Core','Finished pieces wait at D.','Fly the sealed core to the rear of the mounted chest.'),
        ('Boosters','Send bells, frame, right top, left top.','Keep the rider in the left lane during the traverse.')]):
        left=34+i*465
        note(left,129,str(i+1)+'   /   '+name,20,ink,'start',True)
        view(left,158,10.8,-14,-1.)
        block(X(-14),Y(-1),40*10.8,40*10.8,white)
        # Crop only the staging tail above the workshop floor.
        existing(True,True)
        for q in legstock.values():area(q,white,dim,.45)
        if i>0:area(rect(13,25.6,5.98,3.8),gold)
        if i==0:
            area(rect(-7.4,10.,5.98,3.8),gold)
            map_label(-7.4,8.75,'Chest',11)
            path=chestpath
        elif i==1:
            area(rect(3.25,13.255,.94,1.81),aqua)
            map_label(8.38,5.75,'D',11)
            path=corepath
        else:
            area(rect(3.25,13,5.98,1.71),violet)
            area((-1.55,4.45,17.85,19.85),pink)
            area(rect(13,28.46,5.98,1.71),violet)
            path=framepath
        def trace(path,col):
            points=' '.join(f'{X(a):.2f},{Y(c):.2f}' for a,b,c in path)
            svg.append(f'<polyline points="{points}" fill="none" stroke="{col}" stroke-width="2.4" stroke-dasharray="6 3"/>')
            for a,b,c in (path[0],path[-1]):block(X(a)-3,Y(c)-3,6,6,col,'none')
        trace(path,ink)
        if i==2:trace([(4.55,2.3,13),(8.6,high,13),(8.6,high,29.7),(14.9,high,29.7),
                       (14.9,high,29.45),(15.4,high,29.45),(15.4,high,28.2),(15.7,high,28.2),(15.7,high,27.8)],'#be4b33')
        map_label(-7.15,23.55,'Leg racks',11)
        map_label(13,32,'Gantry',11)

        note(left,630,title,16,ink,'start',True)
        note(left,657,body,14,dim)
        ruler(left,688,10.8)
    note(34,758,'Dashed lines show travel above the floor. Red follows the first top around the back of the chest.',15,dim)
    finish('stages')

if __name__=='__main__':
    if failures:sys.exit('FAIL '+', '.join(failures))
    floor(False)
    floor(True)
    section()
    stages()
    print('PASS four drawings')

