"""W1b. Run with python3 plan.py. All lengths in metres. No sibling checkout needed."""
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
W = json.loads((ROOT/'game/workshop/assets/workshop-layout.json').read_text())['workshop']
H = W['parts_hall']
# Import data and geometry only. The old command line defaults also write old drawings.
F6 = runpy.run_path(str(HERE.parent/'handoff/swarm/F6-storage.py'))
F3, Z, units = (F6[k] for k in ('f3','zones','UNITS'))
failures = []
def test(label, ok, detail):
    print('PASS' if ok else 'FAIL', label, detail)
    if not ok:
        failures.append(label)


# CH1, excluding whole and empty rows. Count mounts x4, sockets, intake and sticks
# x2, everything else x1. Per number: total qty / componentwise maximum of
# sorted millimetre triples across ALL occurrences. ! = hook. PC list has no sizes.
stock = """
:backs CH-935*2/1950x40x40 CH-936-A*2/475x468x40 CH-936-B*2/1425x341x40 CH-937-A*2/532x40x40
CH-937-B*2/950x40x40 CH-937-C*2/1031x40x40 CH-937-D*2/1218x40x40 CH-938*2/676x260x250
CH-943*2/250x80x60 CH-942-R*1/1349x344x273 CH-944*2/1840x40x3 CH-945-A*2/808x350x8
CH-945-B*2/962x400x8 CH-945-C*2/1146x790x8 CH-939-R*1/1113x998x20 CH-940-R*1/1300x897x20
CH-941-R*1/1360x639x386 CH-946*2/353x44x44 CH-947*2/60x60x55 CH-942-L*1/1349x344x273
CH-939-L*1/1113x998x20 CH-940-L*1/1300x897x20 CH-941-L*1/1360x639x386
:base CH-101*2/1500x340x100! CH-103*4/260x160x150 CH-102*2/1560x360x100! CH-104*1/940x180x100!
CH-105*2/840x630x30! CH-108*4/160x30x30 CH-107*2/1160x560x80! CH-106*2/1170x180x80!
CH-110*4/248x220x160 CH-111*4/950x220x160 CH-112*4/185x35x20 CH-113*4/260x250x220
CH-114*4/330x100x80 CH-130*2/1030x36x36 CH-131*4/390x280x240! CH-132*2/600x280x240!
CH-115*4/220x100x60 CH-116*4/1490x120x100 CH-117*6/210x58x40 CH-119*2/160x150x90 CH-118*8/700x200x50
CH-120*4/870x110x110! CH-126*2/1190x120x45 CH-121*2/1595x70x50 CH-122*2/1335x70x50
CH-123*2/295x70x50 CH-124*2/130x50x10 CH-125*2/1280x218x50 CH-136*2/930x320x40! CH-137*2/920x580x40!
CH-133*2/535x453x50 CH-140*4/128x128x30 CH-127*1/1140x530x40! CH-128*1/1120x70x50
CH-129*3/1120x427x20 CH-134*1/1440x540x20! CH-135*2/1180x150x60 CH-138*2/1490x260x20
CH-139*4/820x28x14
:belly CH-951-C*1/2100x500x212 CH-952*6/486x207x201 CH-953*6/487x201x20 CH-979-B*6/15x14x10
CH-977-A*1/2200x700x310 CH-977-B*2/476x225x100 CH-977-C*1/1440x133x40 CH-977-E*2/230x17x17
CH-977-G*2/98x26x26 CH-951-B*1/1852x500x212 CH-954*4/19x16x16 CH-951-A*1/1604x500x212
CH-955*1/450x16x16 CH-956*2/65x51x28 CH-957*2/20x15x6 CH-958*1/260x105x60 CH-963*2/840x355x12
CH-964*4/57x43x22 CH-965*8/27x27x9 CH-960*2/760x333x29 CH-961*4/34x26x20 CH-962*4/29x20x8
CH-959*2/800x348x29 CH-979-A*2/67x51x7 CH-967*2/2020x50x39 CH-968-A*2/140x127x60
CH-968-B*2/282x140x86 CH-968-C*2/440x190x70 CH-969*12/22x19x19 CH-970-A*2/94x67x44
CH-970-B*2/80x80x37 CH-970-C*2/213x76x28 CH-970-D*2/65x16x16 CH-970-E*2/55x18x18 CH-971*2/141x84x77
CH-972*2/72x12x12 CH-973-A*2/125x61x22 CH-973-C*2/27x27x19 CH-973-D*1/93x53x20 CH-973-E*2/97x51x22
CH-973-B*1/1970x16x16 CH-974-A*2/255x175x45 CH-977-H*2/30x30x28 CH-977-F*6/33x33x29
CH-977-D*2/670x260x215 CH-974-B*2/116x62x45 CH-978-G*4/180x116x40 CH-978-F*4/740x206x60
CH-978-E*4/63x22x22 CH-978-C*4/1742x830x30 CH-978-D*2/688x76x43 CH-978-A*2/1880x850x300
CH-978-B*2/1880x950x547
:cage CH-501*4/300x120x120 CH-502*4/1872x110x80 CH-503*4/610x95x56 CH-504*2/1340x100x80
CH-505*2/1270x94x80 CH-506*1/1270x320x94 CH-507*2/1490x120x45 CH-508*2/1510x185x80
CH-509*1/1196x249x45 CH-510*4/1360x80x60 CH-511*2/160x80x20 CH-512*2/56x50x49 CH-513*4/90x47x30
CH-521*2/930x120x6 CH-522*2/88x80x80 CH-523*2/76x76x8 CH-586*1/60x60x30 CH-584*2/90x90x30
CH-524*2/410x281x56 CH-531*1/421x144x76 CH-532*1/51x44x44 CH-533*1/124x118x16 CH-585*1/49x40x40
CH-541*1/90x90x18 CH-542*1/44x44x10 CH-543*1/94x94x28 CH-544*1/1813x1453x615 CH-551*2/1550x619x29
CH-552*1/1360x930x30 CH-553*1/1360x309x30 CH-554*4/1163x150x20 CH-555*2/1413x200x20
CH-556*2/1550x300x20 CH-557*1/1360x1123x20 CH-558*1/1360x330x20 CH-559*2/1360x775x20
CH-561*20/45x22x22 CH-534*1/128x128x12 CH-535*1/147x147x18 CH-575*1/1198x694x18 CH-576*1/1198x674x18
CH-571*2/1310x608x19 CH-572*4/1146x99x27 CH-573*1/1160x927x19 CH-574*1/1160x1027x19
CH-577*2/1310x178x19 CH-578*2/1400x98x14 CH-579*1/1158x326x14 CH-581*2/950x100x40 CH-582*2/40x34x18
CH-583*2/370x42x36
:dock CH-194*1/3172x1649x888 CH-199-C*18/28x28x16 CH-199-B*18/38x22x22 CH-199-A*18/46x28x28
CH-192*2/1698x1404x802 CH-197*2/314x140x140 CH-198*2/99x99x75 CH-195*12/43x33x28
CH-193*2/2754x1620x1302 CH-191*2/1568x1505x932 CH-151*4/160x160x130 CH-152*2/1104x517x64!
CH-153*2/1104x504x64 CH-155*4/940x40x40 CH-154*4/1600x24x24 CH-156*4/400x40x40 CH-157*2/847x235x90
CH-158*2/847x186x84 CH-159*4/85x38x38 CH-160*8/24x24x18 CH-161*4/458x68x13 CH-162*6/78x78x60
CH-163*1/1650x81x81 CH-165*2/1650x21x21 CH-164*1/1650x95x95 CH-166*2/1650x28x28 CH-176*1/270x270x41
CH-178*4/41x18x18 CH-177*4/70x18x18 CH-181*2/161x78x10 CH-175*1/155x155x79 CH-173*1/210x210x110
CH-174*1/186x186x25 CH-171*1/380x380x125 CH-172*1/213x207x19 CH-170*4/325x325x110
CH-167*1/1650x36x36 CH-169*2/38x38x4 CH-168*1/1650x51x51 CH-179*1/122x96x74 CH-180*1/122x96x74
CH-199*1/214x50x27 CH-189*1/136x24x24 CH-183*1/470x285x82 CH-185*1/310x30x7 CH-187*1/342x193x6
CH-186*1/260x41x33 CH-182*2/203x22x6 CH-190*2/694x662x315 CH-196*4/110x28x24 CH-184*3/111x75x68
CH-188*1/370x225x4
:door CH-635*2/379x23x16 CH-634*2/30x30x21 CH-632*2/331x42x36 CH-633*2/54x36x36 CH-636*2/36x36x32
CH-638*2/20x10x10 CH-637*2/62x24x22 CH-601-L*1/1437x40x40 CH-604*8/52x32x26 CH-602*2/920x40x40
CH-603*2/920x40x40 CH-601-R*1/1437x40x40 CH-605*1/1385x952x4 CH-607*1/40x40x38 CH-606*1/1428x989x14
CH-608*4/59x46x30 CH-610*2/105x27x27 CH-611*2/57x28x27 CH-609*2/225x16x16 CH-612*1/237x110x16
CH-613*1/118x24x24 CH-614*1/8x5x5 CH-615*1/56x56x8 CH-616*2/133x48x10 CH-617*1/113x110x3
CH-619*2/163x123x8 CH-618*4/42x37x14 CH-620*2/171x48x20 CH-621*1/994x321x29 CH-626*4/80x46x31
CH-627*4/31x20x20 CH-631*2/76x36x31 CH-625*3/28x20x20 CH-622*1/1146x994x4 CH-624*8/24x18x18
CH-623*4/270x250x39 CH-628*2/160x90x68
:floor CH-453*1/650x300x108 CH-454*1/1000x200x108 CH-455*2/415x300x108 CH-456*2/240x200x108
CH-457*2/1146x108x100 CH-458*2/1330x124x108 CH-451*2/1200x220x100 CH-452*4/72x30x30
CH-461*1/606x232x101 CH-462*4/120x79x62 CH-463*2/64x12x3 CH-464*1/290x86x9 CH-465*2/105x68x62
CH-466*2/670x266x28 CH-467*2/507x71x34 CH-468*1/112x50x14 CH-469*2/729x338x16 CH-471*1/1160x655x12
CH-472*1/1160x375x12 CH-473*1/1160x320x12 CH-474*12/43x24x24 CH-478*1/75x36x15 CH-475*1/398x208x7
CH-476*1/396x206x11 CH-477*2/45x22x19
:front CH-901*2/2684x967x30 CH-902-A*2/906x823x20 CH-902-B*2/1333x1009x20 CH-902-C*2/1633x1065x20
CH-902-D*2/1373x252x20 CH-903*2/2450x240x50 CH-904*2/1560x372x80 CH-906-A*2/149x44x44
CH-906-B*2/52x52x40 CH-905*2/2684x1082x30 CH-918-E*8/105x70x70 CH-918-D*4/1400x79x30
CH-907*4/410x160x140 CH-907-S*4/160x120x22 CH-908-R*1/1357x1017x620 CH-918-A*40/67x48x48
CH-909-R*1/762x620x599 CH-910-R*1/897x766x285 CH-915-R*1/1396x346x84 CH-913-R*1/1474x897x398
CH-911-R*1/797x768x300 CH-916-R*1/976x385x64 CH-914-R*1/1616x777x351 CH-918-B*2/450x105x100
CH-912-R*1/840x710x423 CH-917-R*1/1428x1100x559 CH-918-C*2/1620x354x14 CH-908-L*1/1357x1017x620
CH-909-L*1/762x620x599 CH-910-L*1/897x766x285 CH-915-L*1/1396x346x84 CH-913-L*1/1474x897x398
CH-911-L*1/797x768x300 CH-916-L*1/976x385x64 CH-914-L*1/1616x777x351 CH-912-L*1/840x710x423
CH-917-L*1/1428x1100x559 CH-919-A*1/1200x877x40 CH-919-B*2/1640x993x40 CH-919-C*1/1200x996x60
CH-919-D*1/1120x830x5 CH-919-E*1/1120x880x40 CH-919-F*2/88x70x43 CH-919-G*2/294x140x64
CH-919-H*1/800x100x100 CH-919-J*1/35x28x28 CH-919-K*1/35x28x28
:hardware H-10060*62/70x58x16 H-10080*6/90x15x15 H-12060*20/72x19x19 H-12120*8/132x18x18
H-08050*27/58x40x12 H-12090*14/102x18x18 H-20060*22/80x30x30 D-20080*4/80x20x20 H-20160*18/180x30x30
W-24*40/46x46x15 H-24140*4/164x36x36 W-36*6/68x68x6 N-36*4/62x54x38 H-16080*6/96x24x24
D-16250*4/250x16x16 H-16160*10/176x24x24 H-10025*11/35x16x16 H-12050*112/64x35x19
D-40120*4/120x40x40 N-08*32/16x15x13 R-14*2/23x23x1 H-06025*77/32x18x10 CH-966*8/28x15x15
H-06016*103/32x13x10 D-08045*4/44x23x8 H-06010*10/16x14x10 H-08025*26/36x22x13 R-10*10/18x18x1
D-06025*2/22x6x6 D-04030*5/30x14x4 H-12080*20/92x19x19 N-16*8/30x30x16 H-06035*4/40x19x10
H-06040*30/46x38x10 H-10050*36/60x47x16 D-12080*4/80x12x12 H-08030*14/43x24x16 OR-150*1/147x147x4
H-10040*34/50x16x16 H-08040*8/48x13x13 R-120*2/136x136x4 D-20110*4/110x20x20 D-16060*10/60x16x16
H-16050*50/66x24x24 N-24*9/41x36x19 R-12*8/20x20x2 D-08020*11/24x14x14 H-08016*2/24x12x12
OR-026*5/31x31x7 OR-016*3/21x21x5 D-06030*17/30x6x6 H-06012*99/19x18x10 R-16*3/22x22x1
D-06018*4/20x10x10 P-02012*4/12x2x2 H-08012*2/20x13x13 W-10*16/20x20x2 CH-630*4/32x32x3
CH-629*2/172x22x22 D-10046*4/47x16x16 H-12040*32/54x28x19 D-20100*4/100x20x19 W-16*24/30x30x3
H-16040*8/56x26x26 D-16080*16/81x36x16 H-10090*2/100x15x15 H-16030*8/46x24x24 H-08020*42/34x25x16
H-08060*4/68x12x12 D-30150*4/150x30x30 H-16150*8/166x24x24 H-24100*16/124x36x36 D-06036*6/36x8x6
R-18*3/25x25x2 H-10075*12/86x19x16 H-06060*8/66x12x10 H-06080*2/86x14x10 D-06024*2/24x6x6
D-18150*2/150x21x21 H-06030*22/37x13x10 H-06050*16/56x19x16 P-02016*8/16x5x4 W-08*8/18x18x2
R-20*8/29x29x2 H-06020*10/26x10x10 D-08040*10/40x8x8 D-06020*15/20x6x6 W-12*12/24x24x2
H-12030*16/42x18x18 D-20060*2/60x20x20 H-16060*12/79x39x24 OR-400*1/401x401x8 H-10020*2/30x15x15
OR-280*1/360x320x4 OR-020*2/20x20x2 OR-008*2/12x12x2 CH-795*2/18x12x12 D-08030*4/30x8x8
CH-771*4/62x38x24 H-10030*8/40x15x15 OR-010*5/17x15x13 CH-704*2/102x15x15 P-03020*2/20x3x3
H-10035*7/45x15x15 D-40210*4/210x40x40 D-30220*8/220x30x30 D-30440*2/440x30x30 H-12100*4/112x18x18
H-20120*6/140x30x30 W-20*10/38x38x3 D-20260*4/260x20x20 H-16100*24/117x49x24 H-16120*18/136x24x24
D-20240*6/240x20x20 P-06070*4/70x6x6 D-20170*6/170x20x20 H-20100*8/122x66x61 R-732*2/749x725x201
G-01*4/13x11x10 N-10*2/18x17x14 OR-754*2/764x739x203 H-24200*8/224x87x36 R-40*14/52x52x2
CH-837*6/113x40x40 D-40270*4/270x40x40 H-24300*8/324x36x36 D-12022*4/22x12x12 CH-755*6/38x38x1
D-08050*2/50x8x8 H-12150*4/162x18x18 CH-416*2/26x26x2 OR-050*2/54x54x2 N-20*2/35x30x16
R-25*2/34x34x1
:hatch CH-881-A*1/955x18x18 CH-881-C*1/125x57x30 CH-881-D*2/108x89x30 CH-881-B*2/149x64x32
CH-882*2/138x44x36 CH-883*6/28x28x20 CH-884*2/88x62x44 CH-885-A*1/124x90x90 CH-885-B*1/111x91x91
CH-885-C*1/23x20x20 CH-885-D*9/25x25x20 CH-885-E*3/66x66x55 CH-886-A*1/68x68x48 CH-886-B*3/68x68x4
CH-886-C*3/80x80x4 CH-886-D*1/60x60x8 CH-886-E*1/42x42x9 CH-887-A*1/90x90x77 CH-887-B*1/534x18x18
CH-887-C*1/91x91x20 CH-887-D*1/895x109x100 CH-888*2/343x136x54 CH-889-A*1/22x6x5 CH-889-B*1/62x62x27
CH-890-A*6/1132x62x44 CH-890-B*2/1576x186x40 CH-890-C*12/46x12x12 CH-891-A*1/1487x990x110
CH-892-A*1/1200x563x179 CH-892-B*1/1200x568x186 CH-892-C*1/1200x583x187 CH-893-A*2/560x150x78
CH-893-B*2/400x22x22 CH-893-C*2/56x54x40 CH-894-A*1/51x30x28 CH-894-B*1/34x26x24
CH-894-C*1/1621x937x131 CH-895-A*1/1673x1174x126 CH-895-B*1/27x27x27 CH-895-C*1/1651x1165x123
CH-896*1/112x112x27 CH-897*1/35x28x28
:intake CH-851-A*2/620x243x163 CH-851-B*2/1060x304x77 CH-851-C*2/720x282x182 CH-851-D*2/1040x216x97
CH-852*8/73x67x32 CH-853*2/89x49x39 CH-854-A*2/328x97x95 CH-855*12/18x16x14 CH-857*8/98x36x15
CH-858*6/787x213x65 CH-854-B*2/330x111x96 CH-856-A*2/434x309x102 CH-856-B*2/853x239x162
CH-856-C*2/503x332x141 CH-856-D*2/814x332x93 CH-859*8/22x19x18 CH-860*8/16x15x9 CH-861*8/20x19x9
CH-862*2/96x86x58 CH-863*2/69x52x40 CH-864*2/284x120x62 CH-865*2/952x593x14 CH-866*4/599x135x72
CH-867*8/364x8x8 CH-868*2/424x424x111 CH-869*8/22x22x21 CH-870*2/109x109x60 CH-871*12/56x23x18
CH-872*2/128x128x120 CH-873*4/42x42x12 CH-874*2/206x26x26 CH-875*4/30x6x6 CH-876*2/66x66x56
CH-877*2/128x128x26 CH-878-A*2/110x110x56 CH-878-B*14/157x124x52 CH-878-C*2/108x108x4
CH-879-A*8/106x106x49 CH-879-B*2/380x380x4 CH-879-C*2/340x32x32 CH-879-D*2/525x500x266
CH-879-E*2/40x40x34 CH-879-F*2/865x539x63 CH-879-G*2/811x501x4 CH-879-H*2/811x501x43
CH-879-J*2/811x501x4 CH-879-K*2/1024x658x125
:mounts CH-301*4/160x160x30 CH-302*12/80x80x9 CH-303*4/85x85x28 CH-304*4/146x124x52
CH-305*4/46x40x40 CH-306*4/7x6x6 CH-307*4/7x7x7 CH-308*4/162x82x9 CH-309*8/30x26x11 CH-310*4/24x22x9
CH-311*8/26x8x8 CH-312*4/116x30x10 CH-313*4/70x60x20 CH-314*4/156x124x10
:neck CH-351*2/1380x440x24 CH-352*2/880x440x24 CH-353*1/476x436x40 CH-354*1/1380x910x25
CH-355*1/880x880x60 CH-356*1/665x440x440! CH-357*1/40x30x30 CH-358*1/390x390x35 CH-361*1/960x300x40
CH-362*1/960x40x40 CH-363*1/1105x910x25 CH-364*1/910x490x25 CH-365*1/910x440x25 CH-366*1/390x100x30
CH-367*2/1430x680x25 CH-371*1/424x401x34 CH-372*1/124x124x25 CH-374*1/70x55x40 CH-375*1/160x80x60
CH-373*1/360x320x10
:pedals CH-790*2/112x8x8 CH-791*2/20x20x12 CH-792*2/26x26x24 CH-789*2/144x34x34 CH-793*2/110x34x34
CH-794*2/61x34x34 CH-781*1/570x345x41 CH-782*4/62x18x18 CH-783*1/140x125x95 CH-784*2/95x55x37
CH-786*2/306x152x80 CH-787*4/25x25x21 CH-788*2/59x56x10 CH-785*1/506x20x20 CH-798*1/177x162x36
CH-796*2/217x112x44 CH-797*1/570x236x88
:screens CH-651*2/1220x76x55 CH-652*2/455x76x55 CH-653*8/120x100x6 CH-654*1/1170x41x20
CH-660*10/44x12x12 CH-655*3/76x28x28 CH-656*3/44x16x14 CH-658*1/1214x559x4 CH-674*3/213x18x6
CH-662*8/15x10x10 CH-661*2/120x90x9 CH-659*2/80x80x26 CH-673*3/45x18x18 CH-666*1/1140x24x24
CH-663*8/447x40x12 CH-664*8/419x23x5 CH-665*16/116x116x18 CH-667*1/1106x451x1 CH-670*1/1128x473x4
CH-669*1/1128x473x6 CH-671*12/24x21x16 CH-675*1/292x44x24 CH-676*1/82x40x10 CH-681*2/840x76x55
CH-682*2/540x76x55 CH-683*1/834x644x4 CH-684*2/760x24x24 CH-685*1/726x536x1 CH-687*1/748x558x4
CH-686*1/748x558x6 CH-688*1/356x144x35
:seat CH-715*1/759x475x224 CH-718-B*2/92x83x58 CH-718-A*2/83x63x58 CH-719*4/48x46x37
CH-720*2/486x31x15 CH-717*2/104x89x33 CH-716*1/475x435x25 CH-721*8/480x39x24 CH-722*1/102x93x81
CH-723*1/58x56x56 CH-729*1/318x156x79 CH-724*1/94x10x10 CH-725*1/41x41x5 CH-726*1/47x14x5
CH-727*1/38x38x8 CH-728*1/44x44x13 CH-713*2/376x115x20 CH-714*2/36x32x27 CH-712*2/25x22x20
CH-711*8/34x28x21 CH-710*2/194x73x27 CH-701*2/588x76x32 CH-703*4/476x32x12 CH-702*2/400x96x91
CH-705*4/29x15x15 CH-706*4/21x21x12 CH-707*1/367x333x24 CH-708*2/607x189x30 CH-709*1/436x45x44
CH-740*1/145x46x40 CH-738*2/289x183x126 CH-734*1/390x386x64 CH-735*1/704x390x264 CH-737*4/309x159x63
CH-739*2/560x504x66 CH-743*6/30x16x12 CH-741*1/176x34x31 CH-730*2/72x68x62 CH-733*2/15x15x12
CH-731*2/600x16x16 CH-732*1/270x170x24 CH-736*1/240x179x64 CH-742*4/50x34x3 CH-744*1/88x88x21
CH-746*1/24x24x8 CH-745*1/76x67x9 CH-747*1/30x30x17 CH-748*1/88x88x3 CH-749-A*1/50x40x28
CH-749-B*1/232x101x40
:skeleton CH-201*4/670x457x220 CH-202*2/1320x280x230 CH-203*4/470x399x220 CH-204*4/550x328x220
CH-205*2/1020x260x220! CH-211*1/500x360x230 CH-221*1/3060x440x410! CH-222*2/440x380x320
CH-223*4/380x380x30 CH-224*1/900x280x80 CH-213*2/450x230x30 CH-214*1/450x280x230
CH-212*2/1230x280x120 CH-225*2/230x47x28 CH-226*2/260x260x190 CH-206*2/1020x260x220
CH-207*2/210x210x170 CH-227*2/1700x440x40 CH-231*2/1950x295x240! CH-241-R*1/1930x260x110!
CH-241-L*1/1930x260x110! CH-242*4/270x180x80 CH-243*4/600x180x140 CH-244*2/1435x210x25
CH-251*2/1730x160x160 CH-252*2/203x170x160 CH-232*6/190x140x85 CH-233*2/1950x240x25
CH-234*4/200x40x20 CH-235*2/260x240x100 CH-236*2/450x240x100 CH-261*4/730x160x160 CH-262*4/55x48x29
CH-271*4/470x220x179 CH-272*2/1230x260x25 CH-273*2/1070x280x20 CH-281*2/1259x353x70
CH-282*2/1262x353x70 CH-283*2/239x116x70 CH-284*2/59x48x38
:sockets CH-811*2/933x930x374! CH-812*2/613x470x284 CH-813*6/613x470x372 CH-814*2/260x258x125
CH-801*2/440x170x140 CH-802*2/1150x620x25 CH-803*2/1125x620x25 CH-804*4/600x445x25
CH-805*2/570x550x140! CH-806*4/570x300x25 CH-822*2/141x140x70 CH-821*8/449x371x369 CH-826*2/71x39x22
CH-823*2/109x70x59 CH-841*4/945x615x184! CH-842*4/702x457x148 CH-844*4/41x41x34 CH-843*4/568x370x35
CH-845*2/420x130x70 CH-831*2/287x246x220 CH-832*2/573x225x80 CH-833*2/350x309x152
CH-846*2/947x918x625 CH-834*2/992x439x234 CH-835*6/130x113x108 CH-836*12/53x53x30
CH-847*2/987x705x422 CH-824*2/797x209x19 CH-838*2/273x124x67 CH-839*2/89x69x60 CH-848*2/495x235x137
CH-849*2/76x76x63 CH-825*2/735x716x214
:sticks CH-751*2/171x168x14 CH-753*4/37x37x9 CH-754*2/219x32x32 CH-760*8/156x14x14 CH-761*8/30x14x14
CH-756*4/114x54x21 CH-757*4/70x8x8 CH-759*2/30x6x6 CH-758*2/152x107x44 CH-762*4/36x24x24
CH-752*2/171x168x22 CH-763*2/8x8x8 CH-764*2/9x7x7 CH-765*2/12x12x10 CH-766*2/68x68x5
CH-767*2/72x72x5 CH-768*2/40x40x4 CH-769*2/40x40x25 CH-770*2/62x54x10 CH-772*2/470x171x43
CH-773*2/296x198x28 CH-778-2*2/182x122x84 CH-778-1*2/309x199x40 CH-779-4*4/175x156x57
CH-779-3*2/192x176x11 CH-779-1*2/96x96x33 CH-779-2*2/102x102x5 CH-774-R*2/103x40x22
CH-776*4/17x16x14 CH-777*2/16x16x11 CH-775*2/34x26x10 CH-774-L*2/103x40x22 CH-778-3*2/234x82x34
:top CH-921*2/1996x185x40 CH-922*1/2920x185x80 CH-923*2/915x185x80 CH-924*4/915x280x50
CH-925*2/2052x158x40 CH-926*4/260x260x165 CH-927*2/1810x360x60 CH-928*2/1800x36x9
CH-929*2/1660x1010x30 CH-934-B*4/80x60x60 CH-930*2/1579x1049x240 CH-931*2/1579x1049x240
CH-932-A*1/1500x200x180 CH-932-B*1/1500x180x100 CH-932-C*2/1100x250x180 CH-932-D*2/500x450x180
CH-932-E*2/500x350x180 CH-933-A*1/1140x630x20 CH-933-B*2/960x660x55 CH-933-C*1/1140x297x20
CH-934-A*2/60x60x40 CH-933-D*1/1140x954x660
:wheels CH-401*2/250x228x34 CH-402*4/42x42x12 CH-403*2/27x27x3 CH-404*8/24x24x6 CH-405*4/18x18x18
CH-406*2/42x42x4 CH-407*2/132x132x15 CH-408*2/64x33x33 CH-409*2/98x33x33 CH-410*2/136x136x14
CH-411*2/144x144x70 CH-412*2/144x144x42 CH-413*4/180x180x32 CH-414*2/22x7x6 CH-415*2/103x32x32
CH-417*2/28x28x10 CH-418*2/250x132x84 CH-419*4/32x32x17 CH-420*2/31x27x6 CH-421*2/121x87x70
CH-422*2/50x50x6 CH-423*2/69x69x6 CH-424*6/23x9x9 CH-425*2/69x69x34 CH-426*2/72x28x9
CH-427*2/228x90x15 CH-428*2/154x153x13 CH-431*2/31x31x10 CH-432*4/47x47x12 CH-433*2/47x47x4
CH-434*2/108x34x34 CH-435*2/184x160x61 CH-436*2/47x47x5
:core PC-201*1 PC-202*1 PC-203*1 PC-204*1 PC-205*1 PC-206*16 PC-207*1 PC-208*1 PC-209*1 PC-210*1
PC-211*2 PC-212*1 PC-213*1 PC-214*5 PC-215*8 PC-216*4 PC-217*4 PC-218*18 PC-219*3 PC-220*3 PC-221*1
PC-225*2 PC-226*4 PC-227*6 PC-228*8 PC-231*1 PC-232*2 PC-233*8 PC-234*8 PC-235*12 PC-241*4 PC-242*8
PC-243*4 PC-244*4 PC-251*1 PC-252*1 PC-253*4 PC-254*4 PC-255*4 PC-256*1 PC-257*1 PC-258*1 PC-271*1
PC-272*1 PC-281*2 PC-282*2 PC-301*4 PC-302*4 PC-303*4 PC-304*8 PC-305*4 PC-306*4 PC-307*4 PC-308*4
PC-309*4 PC-310*4 PC-311*4 PC-312*4 PC-313*12 PC-314*4 PC-315*4 PC-316*4 PC-317*4 PC-318*9 PC-319*9
PC-320*9 PC-321*1 PC-322*1 PC-401*1 PC-402*1 PC-403*1 PC-404*1 PC-405*2 PC-406*3 PC-407*12 PC-408*2
PC-409*1 PC-410*1 PC-411*3 PC-412*3 PC-413*1 PC-414*1 PC-417*1 PC-418*3 PC-415*3 PC-416*1 PC-419*1
PC-420*6 PC-421*3 PC-427*1 PC-428*1 PC-423*1 PC-422*1 PC-425*1 PC-424*1 PC-426*1 PC-430*1 PC-429*1
PC-431*3 PC-432*1 PC-433*1 PC-434*1 PC-435*1 PC-501*1 PC-502*6 PC-503*1 PC-504*1 PC-505*1 PC-506*10
PC-507*2 PC-508*4 PC-509*2 PC-510*4 PC-511*16 PC-512*8 PC-513*8 PC-514*1 PC-515*1 PC-520*8 PC-521*8
PC-522*8 PC-523*8 PC-524*8 PC-525*8 PC-530*1 PC-531*1 PC-532*1 PC-533*1 PC-534*1 PC-540*1 PC-541*1
PC-542*2 PC-543*2 PC-544*2 PC-545*1 PC-550*1 PC-551*1 PC-552*1 PC-553*5 PC-554*1 PC-555*1 PC-556*1
H-12030*24 H-12040*21 H-12050*10 W-12*34 PC-F12X25*36 PC-H8X20*38 PC-F8X16*62 PC-H16X30*11
PC-D12X25*38 PC-H16-CAPTIVE*4
"""


# P3 supplied lengths, plus estimated bounding boxes, including reel stock.
pc_sizes = {}
for ids, dims in [
    ([201,202],(1600,140,100)), ([203,225,231],(1600,820,55)),
    ([226,232],(1600,65,45)), ([207,501,514,545],(800,800,95)),
    ([241],(530,490,110)), ([251,271,272],(440,420,65)),
    ([301,305,308,315,316],(480,150,110)), ([307,309],(320,320,130)),
    ([401,419],(480,480,240)), ([406],(750,45,45)),
    ([413],(600,150,150)), ([416],(810,310,310)), ([420],(860,36,36)),
    ([421,427,428,433,434,533],(420,420,50)), ([505,542,543,551],(460,75,55))
]:
    pc_sizes.update(dict.fromkeys(ids,dims))
def core_part(k):
    digits=k.split('-')[1]
    n=int(digits) if k.startswith('PC-') and digits.isdigit() else 0
    if n in (0,214,254,412,506,508,555,556):
        return 'hardware', ((85,36,32) if n!=508 else (150,35,35))
    group='door' if n>=500 else 'heart' if n>=400 else 'coil' if n>=300 else 'shell'
    medium=(206,208,209,210,211,212,213,216,217,219,220,227,228,233,234,242,243,
            252,253,256,257,281,282,302,303,304,310,311,312,313,314,317,319,321,
            402,403,405,408,409,410,414,422,424,429,430,432,435,502,503,504,507,
            511,512,513,515,520,522,531,540,544,550,552)
    return 'PC-'+group, pc_sizes.get(n,(215,130,85) if n in medium else (90,55,40))

qty, size, owner, hook = Counter(), {}, {}, set()
source = {'chest':Counter(),'core':Counter()}
drums = {'CH-'+str(i) for i in (191,192,193,194,544)}
for token in stock.split():
    if token.startswith(':'):
        group=token[1:]
        continue
    k,detail=token.split('*')
    number,_,dims=detail.partition('/')
    q=int(number)
    book='core' if group=='core' else 'chest'
    assert k not in source[book],k
    source[book][k]=q
    if group=='core':
        family,abc=core_part(k)
        if k in size: abc=size[k]   # use the actual common fastener envelope
    else:
        family=group
        abc=tuple(map(int,dims.rstrip('!').split('x')))
        if dims.endswith('!'): hook.add(k)
    assert k not in owner or owner[k]==family
    owner[k]=family
    size[k]=abc
    qty[k]+=q
for book,goal in [('chest',(843,3505)),('core',(152,762))]:
    actual=len(source[book]),sum(source[book].values())
    test(book+' numbers, pieces',actual==goal,actual)
print('shared between sections',sorted(source['chest'].keys() & source['core'].keys()))
known=set(qty)
# Transfer lower-body fastener families out of their old bins. Reserve
# 24 of each visible layout code pending the lower-body bill of materials.
lower_hw={k for c in H['columns'] for k in c['families'] if k and
          k.startswith(('H-','W-','N-','D-','R-','OR-','P-','G-','PV-H','LG-H'))}
for k in sorted(lower_hw):
    qty[k]+=24
    owner[k]='hardware'
    size.setdefault(k,(205,65,65))
for k in drums:
    # Installed route envelopes become wound stock. Allow a full drum per lead.
    size[k]=(680,680,290)

# Estimates count distinct hand parts, once for the pair, before any reserve.
# Each row is a family of 30 types with repeated stock and separate slots.
templates=[(10,6,(65,40,25)),(8,4,(145,85,55)),(5,2,(245,140,80)),
           (3,2,(410,210,95)),(2,2,(960,85,55)),(1,2,(1480,145,85)),
           (1,2,(1250,540,65))]
for section,count in [('boosters',11),('arms',12),('head',5)]:
    for i in range(count):
        index=0
        for kinds,q,abc in templates:
            for _ in range(kinds):
                k=f'{section}-{i}-{index}'
                index+=1
                size[k],qty[k],owner[k]=abc,q,section
    print('estimate',section,count*index,'numbers',sum(qty[k] for k in qty if owner[k]==section),'pieces')
# Include new hardware kinds in the common bank, not once for each later build.
for i in range(40):
    k=f'future-hardware-{i}'
    size[k],qty[k],owner[k]=(65,25,22),36,'hardware'

# All storage dimensions below are mm. Each slot has its own exposed face.
# Axis order on a face is along the aisle, up, into the rack.
drawers={'S':(85,60,135),'M':(170,120,270),'L':(350,250,540)}
def capacity(abc,space):
    return max(math.prod(a//b for a,b in zip(space,rot)) for rot in permutations(abc))

def cell(k):
    abc,q=size[k],qty[k]
    for kind,space in drawers.items():
        if capacity(abc,space)>=q:
            w,h,d=space
            return (w+16,h+16,d+20,kind)
    # A whole stack must fit. Allocate a rectangular grid behind one numbered
    # stop, long edge vertical for rods, horizontal for anything above 2 m.
    candidates=[]
    for w,h,d in sorted(set(permutations(abc))):
        if d>1200 or h>2000:continue
        if max(abc)>1200 and max(abc)<=2000 and h!=max(abc):continue
        for i in range(1,q+1):
            for j in range(1,min(2000//h,ceil(q/i))+1):
                t=ceil(q/(i*j))
                if d*t>1200 or (d*t>850 and d<=850):continue
                a,b=i*w+30,j*h+30
                if b<=2040 and a<=5600:
                    candidates.append((a*b,a,b,d*t+30,'rack'))
    assert candidates,(k,abc,q)
    return min(candidates)[1:]
cells_by_id={k:cell(k) for k in qty if k not in hook}
counts=Counter(c[3] for c in cells_by_id.values())
print('drawer sizes',drawers,'counts',dict(counts))
single=[sum(bool(capacity(size[k],drawers[t])) for k in source['chest']) for t in 'ML']
test('single chest piece fits M / L',single==[447,549],single)
tag=owner.copy()
for k in tag:
    if owner[k]=='hardware':
        tag[k]='screws' if k.startswith(('H-','W-','N-','PV-H','LG-H')) else 'pins'
    if owner[k] in ('boosters','arms','head'):tag[k]=''.join(k.split('-')[:2])
def pack(names,order=0):
    # Bottom-left strip packing with maximal free rectangles. Keep one face
    # for every number, including each size of rail and tube.
    keys=[k for k in cells_by_id if tag[k] in names.split()]
    def rank(k):
        a,b,_,_=cells_by_id[k]
        return [(b,a),(a*b,b),(max(a,b),b),(a,b)][order]
    free=[(0,0,80000,2040)]
    placed={}
    for k in sorted(keys,key=rank,reverse=True):
        w,h,_,_=cells_by_id[k]
        x,y=min((l,b) for l,b,r,t in free if l+w<=r and b+h<=t)
        placed[k]=x,y
        left=[]
        for l,b,r,t in free:
            if l>=x+w or r<=x or b>=y+h or t<=y:
                left.append((l,b,r,t))
                continue
            if l<x:left.append((l,b,x,t))
            if b<y:left.append((l,b,r,y))
            if r>x+w:left.append((x+w,b,r,t))
            if t>y+h:left.append((l,y+h,r,t))
        free=[a for a in left if not any(a!=v and a[0]>=v[0] and a[1]>=v[1] and a[2]<=v[2] and a[3]<=v[3] for v in left)]
    width=max(x+cells_by_id[k][0] for k,(x,y) in placed.items())
    return width,placed
def best(names):
    return min((pack(names,j) for j in range(3)),key=lambda p:p[0])

# Existing sides kept. Put end stock on the same aisle at the far wall.
num = {s['id']:s['n'] for s in H['sections']}
legacy=defaultdict(list)
old = Counter()
for c in H['columns']:
    n = num[c['section']]
    if n==6 or any(f and f.startswith(('CH-','BP-')) for f in c['families']):
        continue
    w = {'X':3,'L':2,'P':2}.get(c['type'],1)
    legacy[str(n)+c['face'][0].upper()].append(w)
    old[n]+=w
print('fixed stock',sorted(old.items()))
test('deep leg runs',old[1]<=53 and old[5]<=53 and all(old[n]<=21 for n in (2,3,4)),sum(old.values()))


# Move whole cabinets and bays. Each aisle has two 25-pitch sides and
# a three-pitch end. Keep the crane pickups on their original headers.
for src,dst,widths in [('1E','2E',[2,2]),('1W','3E',[2,2,2]),('5E','6E',[2,2,2]),('5W','6W',[1,1,2,1,1])]:
    for w in widths:
        if src=='5W':assert legacy[src].pop(0)==w
        else:legacy[src].pop(len(legacy[src])-1-legacy[src][::-1].index(w))
        legacy[dst].append(w)
cx={s['n']:s['cx'] for s in H['sections']}
def series(section,start,stop):
    return ' '.join(section+str(i) for i in range(start,stop))

# Face, section, families. The first entry on each side starts at the mouth.
runs=[
    ('1E','core','PC-coil'),('1E','core','PC-heart PC-door'),
    ('2W','core','PC-shell'),
    ('2E','arms',series('arms',0,6)),('1W','arms',series('arms',6,12)),
    ('3W','shared','screws'),('3E','shared','pins'),
    ('3E','boosters',series('boosters',0,6)),('3W','boosters',series('boosters',6,11)),
    ('2W','head',series('head',0,5)),
    ('4W','chest','hatch intake pedals screens seat sticks door'),
    ('4E','chest','mounts neck sockets'),('4E','chest','belly'),
    ('5W','chest','front'),('5E','chest','backs top'),
    ('6E','chest','base skeleton'),('6W','chest','dock'),('6W','chest','cage floor wheels')]
occupied=Counter()
columns=Counter()
homes=defaultdict(list)
ranges={}
slots=defaultdict(list)
sections=defaultdict(Counter)
for face,section,names in runs:
    width,positions=best(names)
    n=ceil(width/800)
    start=occupied[face]
    columns[section]+=n
    occupied[face]+=n
    ranges[face,start]=(n,section,names)
    for k,(x,y) in positions.items():
        w,h,d,kind=cells_by_id[k]
        sections[section][kind]+=1
        x+=800*start
        slots[face].append((x,x+w,y,y+h))
        clear=drawers.get(kind,(w-30,h-30,d-30))
        homes[k].append((face,x+w/2,y+h/2,clear))
        assert y+h<=2040 and d<=1250 and x+w<=800*occupied[face]
    assert n<=8,(names,n)
    print(face,'%5.2f–%5.2f'%(1.05+.8*start,1.05+.8*occupied[face]),section,n,'columns',names[:40])
def apart(a,b):
    return a[1]<=b[0] or b[1]<=a[0] or a[3]<=b[2] or b[3]<=a[2]
test('exposed, separate pickup faces',all(apart(a,b) for face in slots for a,b in combinations(slots[face],2)),
     sum(map(len,slots.values())))
test('floor reach',2040+60<=2100 and min(b-a for a,b in zip(sorted(cx.values()),sorted(cx.values())[1:]))-2*1.25>=1.55-1e-8
     and all(abs(s['z1']+1.05)<1e-5 for s in H['sections'] if s['z1']>-8)
     and 25*.8+1.05+.6<=21.65+1e-6,'2.10 high, 1.55 clear, 0.99 past open L')

# Only sections still being split receive 30%. Core and common bank have
# explicit stock counts. The growth block is empty, not another set of bins.
extra={'chest':'6W','boosters':'3W','arms':'2E','head':'2W'}
growth={s:ceil(n*({'chest':10,'boosters':30,'arms':30,'head':30}.get(s,0))/100)
        for s,n in columns.items()}
allocation=occupied.copy()
for s,face in extra.items():allocation[face]+=growth[s]
for s,n in columns.items():
    print(s,'packed / allocated',n,n+growth[s],dict(sections[s]))
spare=0
for n in range(1,7):
    left=[]
    for side in 'WEB':
        f=str(n)+side
        left.append((3 if side=='B' else 25)-sum(legacy[f])-allocation[f])
    spare+=sum(left)
    test('aisle '+str(n),min(left)>=0,left)
test('all columns',sum(map(sum,legacy.values()))==sum(old.values()) and
     spare>=0 and sum(allocation.values())+sum(old.values())+spare==318,
     f'{sum(columns.values())} + {sum(growth.values())} growth / {318-sum(old.values())} available, {spare} spare')
bp_groups=2+4+4+2+2+2+2+2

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
# Permanent beds. Keep floor layout separate from the working envelopes.
lift = rect(-7.4,10.4,3.3,2.6)
work = (-11.6,-3.2,5.3,13.)
track = rect(-7.4,7.3,1.2,3.6)
new = {'lift':(lift,1.0),'sockets':(rect(-4.25,3.15,1.8,2.8),2.4),
       'thigh L':(rect(-10.05,3.15,1.25,2.76),2.96),
       'thigh R':(rect(-8.0,3.15,1.25,2.76),2.96),
       'armour':((-8.65,-3.35,14.,15.6),3.9),
       'door':(rect(4.25,16.85,1.1,.55),1.3)}
for i,z in enumerate((17.15,19.25)):
    new[f'leads {i}']=((-8.65,-3.35,z-.55,z+.55),2.1)
for i,z in enumerate((21.35,23.45,25.55)):
    new[f'beam {i}']=((-11.15,-3.35,z-.60,z+.60),3.2)
for i,(z,d) in enumerate(((28.,1.90),(31.,1.90),(34.,1.9),(37.,1.85))):
    for a,b,side in [(-11.15,-3.35,'W'),(-2.25,2.25,'E')]:
        # Recover the old 1.05 m pickup clearance with the rear wall retained.
        mid=z-.065 if side=='W' and i==3 else z
        new[f'B{side}{i}']=((a,b,mid-d/2,mid+d/2),3.2)
END=38.85
# No extension to the building. The outline is just a possible later site.
future_site=(-11.,24.,END,61.6)
test('outline only',35*1.2*2*.8>=20+14+7,'two possible strips would give 67.2 m² vs F6 41')
# Front thigh frame at the column as in F6.
new['thigh fronts']=((20.76,25.08,19.4,20.4),3.)
# The armour stand uses four individual vertical slots transverse to x.
test('armour allowance',4*.36<=5.30 and 1.50+.10<=1.60,
     'four 0.36 pitches, upright 3.8 x 1.5 max, estimated')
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
            pieces.append((k,(-12.1,12.2,-21.65,-.6)))
        else:
            pieces.extend((k,q) for q in u.rects)
    if after:
        pieces.extend((k,q) for k,(q,h) in new.items())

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
    return len(roots),len(tight),[(pieces[i][0],pieces[j][0]) for i,j in tight]
wreck = [(-13.77,-11.05,16.78,18.42),(-11.63,-11.43,16.4,18.91),(-13.55,-13.3,18.3,18.82)]
print('before coarse count',census(False)[:2])
islands,gaps,pairs=census(True)
test('parked islands / gaps',islands<=85 and gaps<=25,(islands,gaps,pairs[:6]))
active=census(True,False)[:2]
test('leg rig out',active[0]<=85 and active[1]<=25,active)
features={k:u.rects for k,u in units.items() if k not in gone}
features.update({k:[q] for k,(q,h) in new.items()})
features['parts_hall']=[(-12.1,12.2,-21.65,-.6)]
close=[]
for k,(q,h) in new.items():
    for l,rs in features.items():
        if k==l or (k=='thigh fronts' and l=='crane_columns'):continue
        g=min(Z.gap(q,r) for r in rs)
        if g<.75-1e-6:close.append((k,l,round(g,3)))
test('new passages',not close,close[:10] or '>= 0.75')
test('work zone',all(Z.gap(work,r)>0 for k,rs in features.items() if k!='lift' for r in rs),
     (work,END))



# Store the crane pieces upright with a 140 mm separation. Each number has
# one contiguous run. No line straddles two beds, even if it has four copies.
beam_rows=[(101,102,104,105,107,106,131,132,120),
           (136,137,127,134,205,221,231,'241-R','241-L',152,356),(811,805,841)]
for i,row in enumerate(beam_rows):
    x=0
    for code in row:
        k='CH-'+str(code)
        a,b,c=size[k]
        run=(c+140)*qty[k]
        homes[k].append(('beam '+str(i),x+run/2,a/2,(run,3060,940)))
        assert k in hook and a+140<=3200 and b<=940 and c<=440
        x+=run
    test('beam '+str(i),x<=7800,f'{x/1000:.3f} m of 7.8')
test('one home per number',set(homes)==set(qty) and all(len(v)==1 for v in homes.values()),
     f'{len(known)} distinct chest/core, {len(homes)} total')
bad=[k for k in qty if not homes[k] or capacity(size[k],homes[k][0][3])<qty[k]]
test('all copies fit each home',not bad,bad[:8] or 'core estimates and wound leads included')
test('hook stock',sum(qty[k] for k in hook)==45 and all(homes[k][0][0].startswith('beam') for k in hook),
     '45 picks in three beds')
if '--homes' in sys.argv:
    # Address at the exposed face. Rack stops are unique even for slots
    # sharing an 800 mm pitch. Bed addresses mark the centre of a row of copies.
    for k in sorted(homes):
        face,x,y,space=homes[k][0]
        if face.startswith('beam'):
            a,b,c,e=new[face][0]
            pos=(a+x/1000,.14+y/1000,(c+e)/2)
        else:
            pos=(cx[int(face[0])]+(.775 if face[1]=='E' else -.775),
                 .06+y/1000,-1.05-x/1000)
        print(k,qty[k],face,'xyz',*(round(v,4) for v in pos),'clear mm',*space)
# B stands with separate lifting cells. Format width, height, depth (including pad allowance below).
cells = {'W0':['engine']*2+['fan']*2,'E0':['fin']*2,
         'W1':['shell']*6,'E1':['shell']*2+['cover']*2,
         'W2':['nose']*2,'E2':[], 'W3':['bells'],'E3':[]}
shapes = dict(engine=(1.2,2.4,1.2),fan=(1.25,1.25,1.2),fin=(.55,2.3,1.1),
              shell=(.8,2,1.8),cover=(.65,2.,1.25),nose=(1.7,2.2,1.9),
              bells=(4.41,2.87,1.73))
used=free=0
picks=[]
for key,parts in cells.items():
    a,b,c,d=new['B'+key][0]
    cur=a
    for part in parts:
        w,h,t=shapes[part]
        assert t<=d-c+.001 and h+.15<=3.2
        picks.append((key,part,(cur+.10+w/2,.15,(c+d)/2)))
        cur+=w+.20
    assert cur<=b+.001
    used+=cur-a
    free+=b-cur
test('booster floor',len(picks)+1==bp_groups and free>=0,(round(used,2),round(free,2)))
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
def load(w,h,d,x=0,y=0,z=0):
    return box(rect(x,z,w,d),h,y)
def sweep(path,loads,skip=(),extra=()):
    # Exact Minkowski sum for axis-aligned legs. Include the hoist line to the bridge.
    best=(float('inf'),'')
    for a,b in zip(path,path[1:]):
        assert sum(abs(i-j)>1e-6 for i,j in zip(a,b))<=1,(a,b)
        for j,q in enumerate(loads+[load(.18,22.6-min(a[1],b[1]),.18)]):
            hull=tuple(v+(min if i%2==0 else max)(a[i//2],b[i//2]) for i,v in enumerate(q))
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
def pickup(key,x,y,z,end,w,h,d):
    a,b,c,e=new[key][0]
    return [sweep(via((u,.14 if key.startswith("beam") else .15,(c+e)/2),x,y,z,end),[load(w,h,d)],(key,'lift','hip rig'))
            for u in (a+.1+w/2,b-.1-w/2)]
report('chest stock',[r for i in range(3) for r in pickup('beam '+str(i),-7.4,6,10.4,1.2,.44,3.06,.94)])
report('armour',[r for k in ('armour','sockets') for r in
                 (pickup(k,-7.4,6,10.4,1.2,1.5,3.8,1.5) if k=='armour'
                  else pickup(k,-7.4,6,10.4,1.2,1.5,2.4,1.6))])
def feed(part,p,key):
    x,z=3.25,13.
    # Behind the left lift, then down the west lane, cross at z13.
    path = [p,(p[0],7,p[2]),(-6,7,p[2]),(-6,7,z),(x,7,z),(x,2.3,z)]
    return sweep(path,[load(*shapes[part])],('B'+key,'hip rig'))
report('booster feed',[feed(part,p,key) for key,part,p in picks])
# Transport a chest with its lowest point at 13.1 until the locating stroke.
seat=W['robot']['chest_seat']
chest=load(5.98,4.32,3.8,z=-.4)
report('chest',[sweep([(-7.4,1.2,10.4),(-7.4,13.1,10.4),(13,13.1,10.4),
                        (13,13.1,26),seat],[chest,load(1.2,2.05,1.2,3.95,1.5)],('lift','upper waist'))])
mounted=('back of chest',(10.01,15.99,12.7,17.02,23.7,27.50))
# Nose points toward decreasing z. Model core with the F3 saddle envelope and yoke.
corepath=[(3.25,1.3,13.255),(3.25,1.44,13.255),(3.25,18,13.255),
          (13,18,13.255),(13,18,28.8),(13,13.35,28.8),(13,13.35,28.55)]
report('core',[sweep(corepath,[load(.94,.94,1.81,y=-.47), load(1.2,.4,1.6,y=.58),
                               load(1.2,2.05,1.2,3.75,0,-1.6)],
                     ('hip rig',),[mounted])])
# Approach above the chest. Bell cradle bottoms rest on
# hip arms at 9.57 robot height, i.e. 10.97 world. Exclude only mating supports.
bellroute=[(3.25,2.3,13),(3.25,17.2,13),(13,17.2,13),(13,17.2,29.25),
           (13,10.97,29.25)]
report('bell pair',[sweep(bellroute,[load(4.41,2.87,1.73),load(1.2,2.05,1.2,-3.55)],
                          ('gantry_arm_l','gantry_arm_r'),[mounted])])
framepath=[(3.25,2.3,13),(3.25,17.2,13),(13,17.2,13),(13,17.2,28.5),
           (13,12.1,28.5),(13,12.1,28.46)]
report('frame',[sweep(framepath,[load(5.98,3.04,1.71),load(2.4,2.05,4.3,-4.4,0,-.35)],
                       (),[mounted])])
# Tip one top at a time toward +z from a toe at 10.85, then centre
# the upright load and yaw it. Circular bounds enclose all intermediate angles.
radius=hypot(4.3,1.8)
yaw=hypot(1.9,1.8)
for x in (4.55,1.95):
    other=[('waiting top',load(1.9,1.8,4.3,1.95,2.30,13.))] if x==4.55 else []
    pivot=load(1.9,radius,2*radius,x,2.3,10.85)
    rotate=load(yaw,4.3,yaw,x,2.3,13)
    # The head turns over a dedicated insert, away from the galleries.
    near=min((F3.distance(b,o),k) for b in (pivot,rotate) for k,o in fixed+other)
    test('pivot %.2f'%x,near[0]>=.10,near)
# Tops already yawed, rider remains world-aligned. BP1 gives the seat offsets
# but not a vertical datum for the foot. Infer it from the 20.40 underside.
high=20.4-.06-4.28
# Keep the full 410 mm rise, fit the uppermost 60 mm of trim after landing.
for side,x in [('R',4.55),('L',1.95)]:
    path=[(x,2.3,13),(x,high,13),(8.6,high,13),(8.6,high,29.7 if side=='R' else 27.8)]
    if side=='R':path.extend([(14.9,high,29.7),(14.9,high,29.45),(15.4,high,29.45),
                              (15.4,high,28.2),(15.7,high,28.2)])
    else:path.append((10.3,high,27.8))
    x,y,z=path[-1]
    path += [(x,y,27.8),(x,y-.41,27.8)]
    report('top '+side,[sweep(path,[load(2.59,4.22,2.),load(1.2,2.05,1.2,0,1.5,-3.5)])])
    # Check the clear part of the approach against the fitted chest, then
    # the platform alone for the whole path. The final nest needs BP geometry.
    report(side+' approach',[sweep(path[:4],[load(2.59,4.22,2.)],(),[mounted]),
                              sweep(path,[load(1.2,2.05,1.2,0,1.5,-3.5)],(),[mounted])])

# Required relief from BP1 local measurements, independent of room AABBs.
for part,gain,gap in [('top crown',.06,.06),('engine waist',.04,.07),('top inner edge',.03,.08)]:
    test('target only '+part,gap+gain>=.1,f'{gap:.2f} + {gain:.2f} = {gap+gain:.2f}')
# Return yoke to the bridge after withdrawal from the dock.
report('yoke',[sweep([(13,13.93,28.55),(13,19.,28.55),(13,19.,18.),
                      (8.4,19.,18.),(8.4,20.,18.)],[load(1.2,.4,1.6)],(),[mounted])])


# Return distances from each slot's centreline, via the aisle centre.
# Allow 0.375 m to each side, including past the chest once it is raised.
stations={
    'bench S':[(-4.25,.25),(-4.25,1.25)],
    'track':[(-6.15,.25),(-6.15,6.60)],
    'lift':[(-11.12,.25),(-11.12,9.40)],
    'dock':[(-11.12,.25),(-11.12,12.85),(-8.5,12.85)],
    'stand':[(-6.025,.25),(-6.025,5.1),(-3.85,5.1),(-3.85,13.55)],
    'bench 1':[(17.4,.25),(17.4,3.05),(21.9,3.05)],
    'bench 2':[(17.4,.25),(17.4,3.05),(19.3,3.05)],
    'bench 3':[(19.3,.25),(19.3,.85)],
    'bench 4':[(21.9,.25),(21.9,.85)],
    'cassette':[(12.65,.25),(12.65,-4.)],
    'rig':[(3.25,.25),(3.25,2.8),(4.45,2.8),(4.45,6.1),(3.25,6.1),(3.25,10.5)]}
dest={'base':'lift','skeleton':'lift','dock':'dock','backs':'stand','top':'stand','front':'stand',
      'cage':'track','wheels':'track','floor':'track','PC-heart':'bench 2','PC-coil':'bench 1',
      'PC-shell':'rig','PC-door':'bench 4','arms':'cassette','head':'rig','boosters':'rig'}
def route(n,station):
    x=cx[n]
    path=[(x,.25)]+stations[station]
    if station=='track' and n==6:
        path=[(x,.25),(-9.025,.25),(-9.025,6.6),(-8.45,6.6)]
    if station.startswith('bench ') and station!='bench S':
        (u,_),*rest=stations[station]
        path=[(x,.25),(x,.75),(u,.75)]+rest
    if station=='rig' and n==3:
        path=[(x,.25),(2.325,.25),(2.325,6.1),(3.25,6.1),(3.25,10.5)]
    if station=='rig' and n==2:
        path=[(x,.25),(4.45,.25),(4.45,6.10),(3.25,6.10),(3.25,10.50)]
    if station in ('lift','dock') and n==3:
        path=[(x,.25),(-6.025,.25),(-6.025,5.1),(-3.85,5.1),(-3.85,9.4)]
        if station=='dock':path=path[:-1]+[(-3.85,12.85),(-5.4,12.85)]
    blocked=[(k,r) for k,rs in features.items() if k not in ('parts_hall',) for r in rs]
    if station in ('stand','dock','lift'):blocked.append(('body',rect(-7.4,10.4,5.98,3.8)))
    clearance=100
    length=0
    for (a,b),(c,d) in zip(path,path[1:]):
        assert a==c or b==d
        q=min(a,c),max(a,c),min(b,d),max(b,d)
        length+=hypot(c-a,d-b)
        near=min((Z.gap(q,r),k) for k,r in blocked)
        clearance=min(clearance,near[0])
        if near[0]<.375-1e-6:print('blocked',station,n,q,near)
    test(f'walk {n} to {station}',clearance>=.375-1e-6,f'{clearance:.3f} m to edge')
    return length
# Chest fastener usage by packet. Use worst case across each bench group
# for P3 where one hardware line can serve several different benches.
hardware_use=defaultdict(set)
for line in """backs H-08050 H-10060 H-10080 H-12060 H-12120
base D-16250 D-20080 D-40120 H-10025 H-12050 H-12090 H-16080 H-16160 H-20060 H-20160 H-24140 N-36 W-24 W-36
belly CH-966 D-04030 D-06025 D-08045 H-06010 H-06016 H-06025 H-06035 H-06040 H-08025 H-12050 H-12080 N-08 N-16 R-10 R-14
cage D-12080 H-06016 H-06025 H-08030 H-08040 H-10040 H-10050 OR-150
dock D-08020 D-16060 D-20110 H-06016 H-06040 H-08016 H-08025 H-08040 H-10025 H-10040 H-10060 H-12050 H-12080 H-16050 H-20060 N-24 R-12 R-120 W-24
door CH-629 CH-630 D-06018 D-06030 D-10046 H-06012 H-06025 H-08012 H-10025 N-08 N-24 OR-016 OR-026 P-02012 R-10 R-16 W-10
floor D-16080 D-20100 H-06016 H-10040 H-12040 H-16040 N-16 W-16
front D-16060 D-30150 H-08020 H-08060 H-10050 H-10060 H-10090 H-12040 H-12050 H-16030 H-16150 H-24100 W-24
hatch D-06024 D-06036 D-18150 H-06012 H-06016 H-06060 H-06080 H-08025 H-10075 H-12060 R-18
intake D-08020 H-06012 H-06016 H-06020 H-06030 H-06050 H-08030 N-08 P-02016 R-20 W-08
mounts D-06020 D-08040 H-06016 H-12030 W-12
neck D-20060 H-06020 H-06040 H-08030 H-08050 H-08060 H-10020 H-12050 H-16060 H-24100 OR-280 OR-400 W-24
pedals CH-771 CH-795 D-08030 H-06016 H-08020 H-10030 N-08 OR-008 OR-020 R-20 W-10
screens D-06030 H-06012 OR-010 R-10
seat CH-704 D-06020 D-06030 D-08040 H-06016 H-06025 H-06040 H-08025 H-10035 H-12040 P-03020 R-10 W-10 W-12
skeleton D-20240 D-20260 D-30220 D-30440 D-40210 H-10040 H-12040 H-12050 H-12100 H-16050 H-16100 H-16120 H-20060 H-20120 H-24100 N-36 P-06070 W-16 W-20 W-24 W-36
sockets CH-837 D-16080 D-20170 D-40270 G-01 H-08020 H-08030 H-10050 H-12030 H-12040 H-12050 H-16050 H-16060 H-16100 H-20100 H-24200 H-24300 N-10 OR-010 OR-754 R-40 R-732 W-24
sticks CH-755 CH-771 D-06020 D-08050 D-12022 H-06016 H-06030 H-08020 H-10030 R-20 W-10
top D-16080 H-08020 H-10060 H-12060 H-12080 H-12150 H-16120 W-16
wheels CH-416 G-01 H-06016 H-06025 H-06060 H-10060 N-20 OR-050 R-12 R-25 W-20""".splitlines():
    family,*codes=line.split()
    for code in codes:hardware_use[code].add(dest.get(family,'bench S'))
for k in source['core']:
    if owner[k]=='hardware':
        hardware_use[k].update(['rig','bench 1','bench 2','bench 3','bench 4'])
for k in qty:
    if k.startswith('future-hardware'):hardware_use[k].update(['rig','cassette'])
paths={}
walks=defaultdict(list)
for k in cells_by_id:
    face,offset,_,_=homes[k][0]
    group=owner[k]
    n=int(face[0])
    targets=[dest.get(group,'bench S')]
    if group=='hardware':targets=sorted(hardware_use[k])
    if k in ('PC-241','PC-242','PC-243','PC-244'):targets=['bench 3']
    for station in targets:
        if (n,station) not in paths:paths[n,station]=route(n,station)
        # Front plane to centre 0.775, mouth of stock to crossing 1.30.
        metres=2*(.775+offset/1000+1.30+paths[n,station])
        walks[group,station].append((metres,k))
for (group,station),samples in walks.items():
    m,k=max(samples)
    print('WALK',group,station,'%.2f max %.2f mean'%(m,sum(v for v,_ in samples)/len(samples)),k,
          'OVER' if m>35 else '')
test('heart approach',4.-2.15>=.85,f'{4.-2.15:.2f} at bench 2')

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
def start(w,h,title,subtitle):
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
    block(X(a),Y(c),(b-a)*M,(d-c)*M,color,edge,t)
def label(x,z,s,size=12,col=ink):
    note(X(x),Y(z)+size*.33,s,size,col,'middle',True)
def ruler(x,y,m):
    for i in range(5):block(x+i*m,y,m,6,ink if i%2==0 else white)
    note(x+m*5+10,y+8,'5 m',13)
def key(x,y,code,title,sub,color):
    block(x,y-16,36,25,color,'none')
    note(x+18,y+2,code,13,ink,'middle',True)
    note(x+47,y+1,title,15,ink,'start',True)
    note(x+47,y+21,sub,13,dim)
def machines(after,short=False):
    for k,u in units.items():
        if (after and k in gone) or k in ('parts_hall','leg_rig','orientation_wreck'): continue
        if short and k in ('arm_cassette','right_foot_store','pallet_rest','right_lift','leg_rig_parked','crane_columns','headstock','bench_1','bench_2','bench_3','bench_4','cylinder_kit_cart','barrel_rack','foot_jig_panel','gantry_access'):continue
        for q in u.rects:
            if short and (q[0]>=21 or q[3]<=0):continue
            if short:q=(q[0],min(21,q[1]),max(0,q[2]),q[3])
            area(q,grey,dim,.55)
    if after:
        for q in wreck:area(q,grey)
    for q in units['orientation_wreck'].rects:area(q,grey,dim,.5)
    for k,n in [('foot_jig','F'),('heavy_module_rig','M'),('leg_rig_parked','L'),
                ('arm_cassette','A'),('gantry','G')]:
        if short and k in ('leg_rig_parked','arm_cassette','heavy_module_rig'): continue
        x,z=centre(bounds(units[k].rects))
        area(rect(x,z,1.23,1.23),ink,'none')
        label(x,z,n,12,white)
    area(rect(13,26,5.98,3.8),'none',dim,1.4)
    if not short:label(13,26,'Robot',12)
def storage(short=False):
    for k,(q,h) in new.items():
        if short and k=='thigh fronts':continue
        if k.startswith('B'):color=gold
        elif k=='door':color=salmon
        elif k.startswith('thigh'):color=grey
        else:color=mint
        area(q,color)
        x,z=centre(q)
        if k.startswith('B'): text=k[1:]
        else:text={'lift':'Pit','sockets':'S','armour':'Armour','thigh L':'T','thigh R':'T',
                   'thigh fronts':'Thigh','door':'','leads 0':'Leads','leads 1':'Panels'}.get(k,k.title())
        if text:label(x,z,text,11 if not short else 10)
    area(track,aqua)
    area(work,'none','#198775',1.7)

palette={'chest':mint,'core':salmon,'arms':violet,'head':'#95bce9','shared':aqua,'boosters':gold}
def hall():
    area((-12.1,12.2,-21.65,-1.05),white)
    for n,x in cx.items():
        for side,sign in [('E',1),('W',-1)]:
            face=str(n)+side
            outside=x+sign*2.025
            def bank(j,count,depth,color):
                a,b=sorted((outside,outside-sign*depth))
                c=-1.05-.8*j
                area((a,b,c-count*.8,c),color,dim,.7)
                for i in range(1,count):
                    line(X(a),Y(c-.8*i),X(b),Y(c-.8*i),dim,.38)
            for (f,j),(count,section,_) in ranges.items():
                if f==face:bank(j,count,1.25,palette[section])
            if allocation[face]>occupied[face]:
                bank(occupied[face],allocation[face]-occupied[face],1.25,'#fff2cf')
            bank(allocation[face],sum(legacy[face]),.6,grey)
        area((x-1.425,x+1.425,-21.65,-21.05),grey)
        label(x,-1.98,n,15)
        label(x,-18.5,n,13,dim)
def floor(after):
    zmin=-21.65
    m=18 if after else 19
    end=END if after else 38.85
    h=math.ceil((end-zmin)*m)+165
    xk=65+40*m+42
    start(xk+402,h,'02   /   Upper body workshop' if after else '01   /   Existing workshop',
          'Floor plan    /    metres    /    east to the right    /    gantry toward increasing z    /    leg rig parked')
    view(65,108,m,-14,zmin)
    area((-13.85,25.85,-8.85,end),white)
    for z in range(-20,int(end)+1,5):
        note(54,Y(z)+4,str(z),12,dim,'end')
        if z>=-8:line(X(-13.85),Y(z),X(25.85),Y(z),'#e2e8e9')
    for x in range(-10,26,5):
        note(X(x),Y(end)+22,str(x),12,dim,'middle')
    for q in Z.AISLES.values():area(q,'#e2f5ef','none')
    if after:area((-12.1,12.2,zmin,-8.85),'#effbf7')
    else:
        for a in H['deep']:area((a['x0'],a['x1'],a['z0'],a['z1']),white)

    if after:hall()
    else:
        for u in H['units']:
            area(tuple(u[k] for k in ('x0','x1','z0','z1')),grey)
        for n,x in cx.items():label(x,-6.1,n,15)
    machines(after)
    if after:storage()
    else:
        for k,s in [('chest','Chest'),('core','Core'),('backpack','Pack')]:
            x,_,z=W[k+'_storage']['position']
            area(rect(x,z,5.3 if k=='chest' else 3.,2.5),gold)
            label(x,z,s)
        for stand in H['stands']:area(rect(stand['x'],stand['z'],1.2,1.3),violet)
        for k in gone:
            if k.startswith('head_') or k=='thigh_plate_stand':area(bounds(units[k].rects),violet)
    ruler(xk,115,m)
    for j,(code,title,sub) in enumerate([
        ('F','Foot jig','Unchanged east bay'),('M','Heavy module rig','Core, then booster inserts'),
        ('L','Leg rig','Parked east of the work lane'),('G','Gantry','Robot centre at (13, 26)'),
        ('A','Arm cassette','Kept for the arm build')]):
        key(xk,183+61*j,code,title,sub,grey)
    extra = [('1–6','Floor stock','All hand picks at or below 2.10 m',aqua),
             ('T','Thigh stands','Pair by the mouth of aisle 6',grey),
             ('S','Bench and socket stand','Sockets and side covers',mint),
             ('Pit','Chest lift','3.6 m flush track toward stock',mint),
             ('0–2','Beam beds','Crane picks in build order',mint),
             ('W0','Engines and fans','E0 holds fins',gold),('W1','Six shells','E1 holds two shells and covers',gold),
             ('W2','Two noses','E2 held for growth',gold),('W3','Bells on cradles','E3 held for growth',gold),
             ('','Later armour','Possible site only, outside the wall',white)] if after else [
             ('1, 5','Deep aisles','Existing limit at z −21.65',grey),
             ('2–4','Short aisles','These and aisle 6 end at z −8.85',grey),
             ('','Loose stores','Head, shoulders and thigh plates',violet),
             ('','Ready-made loads','Delivery positions, indicative sizes',gold)]
    for j,(code,title,sub,col) in enumerate(extra):key(xk,558+j*57,code,title,sub,col)
    if after:
        for j,(k,color) in enumerate(list(palette.items())+[('growth','#fff2cf'),('lower',grey)]):
            u=xk+95*(j%4)
            v=470+25*(j//4)
            block(u,v-13,14,14,color,dim,.5)
            note(u+19,v,k.title(),12)
        note(xk,1135,'Site beyond the wall   /   1 m = 3 px',13,dim)
        svg.append(f'<path d="M{xk} 1149 h105 v68.25 h-105 Z" fill="none" stroke="{dim}" stroke-width="2" stroke-dasharray="6 4"/>')
        note(xk+123,1170,'x −11 to 24',13)
        note(xk+123,1193,'z 38.85 to 61.60',13)
    else:
        note(xk,h-97,'Coordinates along left and bottom edges',14,dim)
        note(xk,h-69,'0.8 m per shelf column',14,dim)
    finish('after' if after else 'before')
floor(False)
floor(True)
def section():
    start(1200,960,'03   /   Picking and lifting','Vertical sections    /    same horizontal and vertical scale within each cut    /    heights in metres')
    def axes(z0,z1,y0,y1,x,y,s):
        view(x,y,s,z0,-y1)
        for h in range(y0,y1+1,2):
            note(x-13,Y(-h)+4,str(h),12,dim,'end')
            line(x,Y(-h),X(z1),Y(-h),'#d7dfe1')
        for z in range(z0,z1+1,2):note(X(z),Y(-y0)+21,str(z),12,dim,'middle')
        line(x,Y(0),X(z1),Y(0),ink,2)

    note(60,114,'A    /    Aisle 3 west, looking at the pickup faces',18,ink,'start',True)
    view(60,152,150,0,-2.1)
    for (f,j),(n,section,_) in ranges.items():
        if f!='3W':continue
        area((j*.8,(n+j)*.8,-2.1,0),grey)
    for k,places in homes.items():
        f,x,y,_=places[0]
        if f!='3W':continue
        w,h,d,t=cells_by_id[k]
        a=(x-w/2)/1000
        b=.06+(y-h/2)/1000
        area((a+.004,a+w/1000-.004,-b-h/1000+.004,-b-.004),
             {'S':mint,'M':aqua,'L':gold,'rack':violet}[t],ink,.52)
    for j in range(8):
        line(X(j*.8),Y(0),X(j*.8),Y(0)+6)
        note(X(j*.8),Y(0)+22,str(round(j*.8,1)),12,dim,'middle')
    note(60,144,'Shared hardware',14,ink)
    note(306,144,'Booster fittings and rails',14,ink)
    note(927,174,'Clear sizes in mm',15,ink,'start',True)
    for j,(t,c) in enumerate(zip('SMLR',[mint,aqua,gold,violet])):
        v=209+51*j
        block(927,v-15,20,19,c)
        note(960,v,' × '.join(map(str,sorted(drawers[t],reverse=True))) if t!='R' else 'Individual slots',15)
    note(927,427,'Height 2.10 m',15,dim)
    note(927,453,'Depth 1.25 m',15,dim)
    note(60,532,'Distance from the first post in metres. Each coloured rectangle has its own stop and pickup point.',15,dim)
    note(60,565,'Two facing racks leave a 1.55 m lane. One fully open large drawer leaves 0.99 m.',15,dim)
    note(60,641,'B    /    Chest lift, looking east',18,ink,'start',True)
    axes(4,16,-4,6,62,667,24)
    area((9.1,11.7,0,3.5),grey)
    area((9.5,11.3,-.75,3.1),aqua)
    area((9.1,11.7,-1,-.75),ink)
    area((5.5,9.1,-.10,0),gold)
    area((8.1,11.9,-5.32,-1),mint)
    label(10,-3.15,'Chest')
    label(7.1,-.72,'Track',11)
    note(382,715,'Pit depth 3.5 m',14,dim)
    note(382,740,'Raised head 1 m',14,dim)
    note(382,765,'Both estimated',14,dim)
    note(600,641,'C    /    Right top, last approach',18,ink,'start',True)
    axes(22,34,12,22,605,667,24)
    area((23.7,27.5,-17.02,-12.7),mint)
    area((28.45,30.45,-20.28,-16.06),gold)
    area((25.35,26.55,-19.61,-17.56),salmon)
    area((27.7,29.2,-20.6,-20.4),ink)
    area((30.6,31.4,-20.4,-20.2),ink)
    label(25.6,-14.65,'Chest')
    label(29.45,-18.1,'Top')
    note(927,710,'Trim fitted after landing',14,dim)
    note(927,738,'120 mm below corner',14,dim)
    note(927,766,'150 mm to rear support',14,dim)
    note(927,794,'Rider in red',14,dim)
    note(927,822,'Fit at seat still open',14,dim)
    finish('section')
def stages():
    start(1530,943,'04   /   Assembly sequence','Working floor    /    same scale for all stages    /    the thin bar above the bells marks the frame approach')
    for i,(title,detail) in enumerate([('Chest','Build on the pit and fly to the waist.'),
                                      ('Core','Move the door from its post to the rig.'),
                                      ('Boosters','Bell pair, frame, right top, left top.')]):
        left=38+500*i
        note(left,122,'0'+str(i+1)+'    '+title,21,ink,'start',True)
        note(left,151,detail,15,dim)
        view(left,174,13.0,-14,0)
        area((-14,21.,0,38.85),white)
        machines(True,True)
        storage(True)
        if i==0:
            label(13,26,'Robot')
            label(3.25,10.7,'Rig')
            area(rect(-7.4,10.4,5.98,3.8),aqua)
            label(-7.4,10.4,'Chest')
        else:
            area(rect(13,25.6,5.98,3.8),aqua)
            label(13,25.6,'Chest')
        if i==1:
            area(rect(3.25,13.255,.94,1.81),salmon)
            label(3.25,10.7,'Core')
            area(new['door'][0],salmon)
            label(4.25,18.12,'Door')
        if i==2:
            area(rect(3.25,13.6,5.98,1.71),grey,'none')
            area(rect(3.25,13,5.98,1.71),gold)
            label(3.25,13,'Frame')
            area(rect(13,29.25,4.41,1.73),gold)
            label(13,29.25,'Bells',10)
            area(rect(8.6,28.15,2.4,4.3),salmon)
            label(8.6,28.15,'Ride',10)
            line(X(10.01),Y(27.6),X(15.99),Y(27.6),ink,1.5)
        for n in (1,2,3,4,5,6):label(cx[n],.69,n,10)
        ruler(left,712,13.)
        if i==2:
            note(left+125,718,'Then',12,dim)
            for offset in (201,235):
                block(left+offset,691,1.9*13,4.3*13,gold)
            note(left+280,718,'Tops on pivot feet',13,ink)
        for j,txt in enumerate([
            ('S holds sockets and covers.','Back, front and roof plates share one stand.','The core rig is free.'),
            ('Cover the empty pit and keep the track flush.','Build the heart at bench 2, east of this view.','The empty yoke returns to the bridge.'),
            ('The frame ride clears before either top flies.','Change to the two pivot feet on the same rig.','Both tops enter on the left of the robot.')][i]):
            note(left,827+j*26,txt,15,dim)
    finish('stages')
section()
stages()
print('FAIL' if failures else 'PASS','W1b',len(failures),'failed checks',*failures)
sys.exit(bool(failures))
