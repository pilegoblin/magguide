# Hand-laid top-down venue map, arranged from the 2026 MAGFest poster.
# Edit the tables below, then run:  python3 tools/map_layout.py
# It rewrites the MAP constant in index.html, and warns about overlapping rooms and about
# Guidebook locations that match no room (or more than one).
import json, re, urllib.request, pathlib
SRC = 'https://s3.amazonaws.com/media.guidebook.com/service/guide_bundle_data/SPUoRqaywLZDAjQrtYzgVCJK8IFPs8sj9grAEuLR.json'
PAGE = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
# level id, title, x, y (where the level panel sits on the canvas)
LEVELS = [('ball','Ballroom level',0,0),('nh','National Harbor (upstairs)',500,0),('lobby','Lobby & mezzanine',500,140),
          ('expo','Atrium & Expo Halls',0,330),('river','Riverview Ballroom',290,330),('else','Elsewhere',290,440)]
# level, name, hotel room, kind, [Guidebook location substrings], x, y, w, h   (level-local units)
ROOMS = [
 ('ball','Panels 2','Baltimore 3/4/5','panels',['Panels 2 ('],50,10,58,18),
 ('ball','Panels 3','Baltimore 1/2','panels',['Panels 3 ('],112,12,36,14),
 ('ball','Jam Clinic','Annapolis 2/3/4','music',['Jam Clinic'],154,10,46,16),
 ('ball','Orchestra panels','Woodrow Wilson C','music',['Woodrow Wilson Ballroom C'],50,38,28,18),
 ('ball','Orchestra workshop','Woodrow Wilson D','music',['Woodrow Wilson Ballroom D'],80,38,28,18),
 ('ball','Panels queue','','other',[],112,40,30,12),
 ('ball','Soapbox','Annapolis 1','panels',['Soapbox'],166,32,30,12),
 ('ball','Arena','Woodrow Wilson A','panels',['Arena ('],50,64,80,26),
 ('ball','Panels 1','Cherry Blossom Ballroom','panels',['Panels 1 ('],50,100,86,32),
 ('ball','Gazebo','','other',[],158,108,12,12),
 ('ball','Zombie Tag','Magnolia 3','gaming',['Zombie Tag'],6,124,30,12),
 ('ball','LARP 2','Magnolia 2','gaming',['LARP 2'],6,140,30,12),
 ('ball','LARP 1','Magnolia 1','gaming',['LARP 1'],6,156,30,12),
 ('ball','Panels HQ','','other',[],206,96,36,9),
 ('ball','XP Stage','Maryland Foyer','music',['XP Stage','Xpansion Pack'],262,4,110,10),
 ('ball','Badge pickup (Fri–Sun)','Maryland Desk C','services',['Maryland Ballroom Desk C'],256,18,9,64),
 ('ball','Museum & Retro Arcade','Maryland C','gaming',['Museum'],268,18,32,64),
 ('ball','LAN','Maryland A/B/D','gaming',['LAN (','LAN - '],303,18,69,64),
 ('ball','Panels 4','Chesapeake A/B/C','panels',['Panels 4 ('],306,96,36,14),
 ('ball','VR Zone','Chesapeake D/E/F','gaming',['VRZone'],346,96,36,14),
 ('ball','Panels 6','Chesapeake 7/8/9','panels',['Panels 6 ('],386,96,36,14),
 ('ball','Panels 7','Chesapeake 10/11','panels',['Panels 7 ('],426,96,36,14),
 ('ball','Info Desk','Potomac Coat Check','services',['Info Desk'],306,118,22,12),
 ('ball','Panels 5','Chesapeake 1/2/3','panels',['Panels 5 ('],332,118,42,14),
 ('ball','magFAST','Chesapeake 4/5/6','gaming',['magFAST'],378,118,42,14),
 ('ball','Promo tables & VRChat','Chesapeake pre-function','other',['Promo Tables','VRChat'],258,142,48,10),
 ('ball','Security','Camellia 3/4','services',['Security ('],258,156,34,12),
 ('ball','First Aid','Camellia 1/2','services',['First Aid'],296,156,34,12),
 ('ball','STOPS','Azalea 2','services',['STOPS'],258,172,24,10),
 ('ball','Quiet Room','Azalea 3','services',['Quiet Room'],286,172,44,10),
 ('ball','Chipspace','Potomac Foyer','music',['Chipspace'],340,160,9,62),
 ('ball','Main Concerts','Potomac Ballroom','music',['Potomac Ballroom'],354,148,96,84),
 ('ball','Rock Island merch','Potomac 1/2','shopping',['Rock Island'],354,238,36,12),
 ('nh','Pathfinder & Starfinder Society','National Harbor 12/13','gaming',['National Harbor 12/13'],36,6,56,16),
 ('nh','Pathfinder Freeplay 1','NH 14','gaming',['National Harbor 14'],96,6,32,14),
 ('nh','Pathfinder Freeplay 2','NH 15','gaming',['National Harbor 15'],132,6,32,14),
 ('nh','Simulations','National Harbor 10/11','gaming',['National Harbor 10/11'],8,28,52,18),
 ('nh','MAGPIE Nest','NH 8','panels',['National Harbor 8'],96,26,28,12),
 ('nh','Werewolf & deception games','National Harbor 9','gaming',['National Harbor 9'],128,26,36,14),
 ('nh','D&D & MAGScouts','National Harbor 4/5','gaming',['National Harbor 4/5'],66,46,46,16),
 ('nh','Role-playing games','National Harbor 6/7','gaming',['National Harbor 6/7'],116,46,48,16),
 ('nh','CCG','National Harbor 2/3','gaming',['National Harbor 2/3'],40,68,60,20),
 ('lobby','Hotel check-in','','other',[],30,8,62,28),
 ('lobby','Belvedere Lobby Bar','','music',['Belvedere'],30,42,62,12),
 ('lobby','Spa','','other',[],118,8,32,12),
 ('lobby','Spa','','other',[],118,24,42,14),
 ('lobby','Bell services','','other',[],4,58,22,9),
 ('lobby','Pose lounge','','other',[],30,60,24,9),
 ('expo','Consoles','Expo Hall A','gaming',['(Expo Hall A)'],96,8,150,28),
 ('expo','Marketplace','Expo Hall B','shopping',['Marketplace'],96,39,150,28),
 ('expo','Charity','Hall C front','shopping',['Charity'],96,70,22,28),
 ('expo','Indie Games','Expo Hall C','gaming',['Indie Games (','Indie Hall'],121,70,125,28),
 ('expo','Arcade','Expo Hall D','gaming',['(Expo Hall D)'],96,101,150,28),
 ('expo','Registration','Expo Hall E · also studio photoshoots','services',['Registration (Expo Hall E)','Studio Photoshoots'],96,132,118,24),
 ('expo','MAGFest Merch','Expo Hall E','shopping',['MAGFest Merch'],217,132,29,24),
 ('expo','Accessibility','Expo Hall E reg desk','services',['Accessibility'],96,159,34,10),
 ('expo','Lockers','Outside Expo Hall E','services',['Lockers'],68,8,9,46),
 ('expo','Cosplay HQ','Repair & prop check','services',['Cosplay HQ'],44,110,40,12),
 ('expo','Harbor Social','','other',[],4,94,36,30),
 ('expo','Potomac District Cafe','','other',[],48,130,36,24),
 ('expo','Cosplay fountain','Atrium','services',['Fountain'],18,138,20,20),
 ('expo','Key Provisions','','other',[],4,170,28,9),
 ('expo','Makerspace Classroom 2','Eastern Shore 3','panels',['Eastern Shore 3'],4,184,30,14),
 ('expo','Makerspace social & Paint and Take','Eastern Shore 2','panels',['Eastern Shore 2'],38,184,46,14),
 ('expo','Makerspace Classroom 1','Eastern Shore 1','panels',['Eastern Shore 1'],38,202,46,12),
 ('river','Tabletop: MITS Indie Showcase','Riverview 4/5','gaming',['RiverView Ballroom 4/5'],62,8,60,16),
 ('river','Tabletop tournaments','Riverview 2/3','gaming',['RiverView Ballroom 2/3'],34,28,62,16),
 ('river','Tabletop panels','Riverview 1','panels',['RiverView Ballroom 1)'],6,50,36,14),
 ('river','Tabletop freeplay','Riverview A/B','gaming',['Riverview Ballroom A,B'],48,48,76,18),
 ('else',"Poe's Nightclub",'Lookout, 18th floor · hotel elevators','music',["Poe's Nightclub"],0,0,104,26),
 ('else','Shuttle bus loop','Outside the hotel · all routes','services',['Bus Loop'],0,32,104,26),
]
# Floor slabs (level-local); rooms sit on them, the gaps read as walkways.
FLOORS = [
 ('ball',44,4,164,134),('ball',0,116,56,58),('ball',200,86,110,50),('ball',250,0,128,88),('ball',300,88,166,50),('ball',240,136,100,52),('ball',332,140,124,116),
 ('nh',0,0,170,94),
 ('lobby',0,0,166,76),
 ('expo',90,2,162,172),('expo',62,2,30,172),('expo',0,88,94,132),
 ('river',0,0,130,72),
]
# wc restroom, ag all-gender, fam family, ev elevator, es escalator/stairs (level-local)
MARKS = [
 ('ag','ball',60,32),('ev','ball',152,60),('wc','ball',161,60),('wc','ball',142,96),('ev','ball',44,170),('es','ball',196,124),
 ('ag','ball',252,92),('ev','ball',261,92),('es','ball',270,92),('es','ball',300,130),('wc','ball',340,144),('ev','ball',246,150),('wc','ball',246,159),('es','ball',336,188),
 ('wc','nh',8,58),('ev','nh',17,58),('es','nh',26,58),('es','nh',110,74),('wc','nh',119,74),
 ('fam','lobby',100,8),('es','lobby',108,44),('ag','lobby',117,44),('es','lobby',100,26),('ev','lobby',14,48),('es','lobby',160,52),('es','lobby',158,8),
 ('ev','expo',85,60),('ag','expo',85,70),('wc','expo',85,80),('ev','expo',85,96),('wc','expo',85,126),('es','expo',72,160),('wc','expo',140,165),('wc','expo',170,165),
 ('es','expo',46,100),('wc','expo',8,132),('ev','expo',8,158),('es','expo',30,164),
 ('ag','river',14,14),
]
off = {l[0]: (l[2], l[3] + 22) for l in LEVELS}   # 22 = room for the level title
mx = lambda lv, x, y: (x + off[lv][0], y + off[lv][1])
rooms = [[lv, n, sub, k, q, *mx(lv, x, y), w, h] for lv, n, sub, k, q, x, y, w, h in ROOMS]
floors = [[*mx(lv, x, y), w, h] for lv, x, y, w, h in FLOORS]
marks = [[k, *mx(lv, x, y)] for k, lv, x, y in MARKS]
levels = []
for lv, t, x, y in LEVELS:
    xs = [r for r in rooms if r[0] == lv]
    fl = [f for f, (l, *_ ) in zip(floors, FLOORS) if l == lv] or [[r[5], r[6], r[7], r[8]] for r in xs]
    levels.append([lv, t, x, y, max(f[0] + f[2] for f in fl) - x, max(f[1] + f[3] for f in fl) - y])
# no two rooms on a level may overlap
for i, a in enumerate(rooms):
    for b in rooms[i+1:]:
        if a[0] == b[0] and a[5] < b[5]+b[7] and b[5] < a[5]+a[7] and a[6] < b[6]+b[8] and b[6] < a[6]+a[8]: print('OVERLAP', a[1], '/', b[1])
data = 'const MAP = ' + json.dumps({'levels': levels, 'rooms': rooms, 'floors': floors, 'marks': marks}, ensure_ascii=False, separators=(',', ':')) + ';'
page = PAGE.read_text()
page, n = re.subn(r'const MAP = \{.*?\};', lambda m: data, page, count=1, flags=re.S)
assert n == 1, 'MAP constant not found in index.html'
PAGE.write_text(page)
d = json.load(urllib.request.urlopen(SRC))
for l in sorted(x['name'] for x in d['guidebook_location']):
    hits = [r[1] for r in rooms if any(s.lower() in l.lower() for s in r[4])]
    if len(hits) != 1: print('  LOCATION', hits or 'NONE', '<-', l)
print('ok', len(rooms), 'rooms')
