"""Which plain, turned, bought and laid-in pieces of the arm are made together, and how: read batch.py's first page and the boosters'. Drawing numbers without AR- or the hand, measures in millimetres along the design's own rods."""
SETS = {
    'bone_simple': {
        '162': '',
        '163': '= 0/0 0/17.6 2.6/20 113.8/20 115/18.8 115/0',
        '165': ('do', 'keyway'),
        '166': '= n36 0/60.5c.8 0/98c.8 5/98 8/93 8/60.5c.8',
        '167': ('do', 'nut', 80),
        '168': '= n36 0/0 0/108.3 1.5/109.98 4.625/106.98 7.75/109.98 10.875/106.98 14/109.98 17.125/106.98 20.25/109.98 23.375/106.98 26.5/109.98 39/62 39/0',
        '172': '',
        '173': ('do', 'sleeve'),
        '175': '',
        '176': ('do', 'clamp'),
        '177': ('do', 'gland'),
        '178': '= 0/11c1.5 0/14.5c2 g14.7:2.5,1.9 16/14.5 16/19c1.2 19/19c1.2 19/11c1.5',
        '179': ('cable', 12, 10),
        '180': ('do', 'plug'),
        '181': '',
        '182': '',
        '183': ('do', 'lid'),
        '185': '1: s3:2.6,1.5',
        '186': '',
        '187': ('do', 'nut', 13.2),
    },
    'elbow_simple': {
        '253': ('do', 'socket'),
        '256': '= n36 0/80.2c.8 0/110c1.5 9.8/110c1.5 9.8/95 59.8/95c1.5 59.8/80.2c.8',
        '258': '0: y0:4,8,.55,70,125 y4.8:4,8,.55,70,125',
        '260': '',
        '262': '= 0/0 0/27.5 2.8/30 150/30 150/56c1.5 165/56c1.5 165/0',
        '264': ('do', 'valve'),
    },
    'shells_simple': dict.fromkeys(['737', '738', '741', '742', '744', '755', '756', '757'], ''),
    'frame_simple': dict.fromkeys(['334', '335', '336', '342', '343', '344', '347', '348'], ''),
    'tray_simple': dict.fromkeys(['383', '384', '391', '392', '394'], ''),
    'cooler_simple': dict.fromkeys(['434', '435', '438', '440', '441', '445', '450', '452', '458', '459'], ''),
    'ram_simple': dict.fromkeys(['304', '306', '308', '310', '311', '313', '314', '315', '316', '317', '318'], ''),
    'wrist_simple': dict.fromkeys(['462', '464', '474', '476', '478', '479', '481', '482', '483'], ''),
    'wram_simple': dict.fromkeys(['516', '520', '521', '522', '524', '525'], ''),
    'ring_simple': dict.fromkeys(['204', '205', '206', '215', '220', '221', '222', '224', '226', '227'], ''),
    'motor_simple': dict.fromkeys(['101', '102', '103', '104', '106', '107', '111', '114', '116', '117', '119', '125', '127', '130', '132', '133', '134', '136', '137', '138', '140', '141', '143', '144', '145', '146'], ''),
    'lines_simple': dict.fromkeys(['351', '352', '353', '354', '355', '356', '359-E', '359-F', '360-A', '360-B', '360-C', '360-E', '362', '363', '364-A', '372-B', '373', '374', '376', '377-A', '377-B', '378', '379'], ''),
}
SETS['shells_simple']['755'] = ('coil', 2, 10)
SETS['tray_simple']['391'] = ('coil', 3, 6)
SETS['ring_simple']['205'] = ('coil', 3, 8)
SETS['motor_simple']['125'] = ('coil', 1.2, 5)
SETS['lines_simple']['377-B'] = ('coil', .7, 8)
LIMIT = {}                                    # triangles, where the design's own limit isn't it
GROWN = {}                                    # metres a part may stand out past the design's solid
GIVES = {}                                    # number: (why it goes in between its own page's parts, which of them give way)
