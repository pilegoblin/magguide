# Venue map for index.html, laid out from Gaylord National's own floor plans:
#   - convention center ballroom level + National Harbor rooms: the top-down "Floor Plans, Key Locations" sheet
#     (https://ecs.confex.com/ecs/f/dizthyxljfdd)
#   - hotel ballroom wing + exhibition hall: Gaylord's convention center sheet, rotated to match
#     (https://hfsa.org/sites/default/files/2022-09/ASM2022_National_Gaylord_Map_Final_Program.pdf)
#   - lobby / lower atrium: Gaylord overview map (schematic); RiverView Ballroom is approximate (no public plan).
# Every map is drawn with north = the convention center, river to the east.
# MAGFest uses of each room come from the 2027 Guidebook location names.
#
# Edit the tables below, then run:  python3 tools/map_layout.py
# It rewrites the MAP constant in index.html and warns about overlapping rooms and about
# Guidebook locations that match no room (or more than one).
import json, re, urllib.request, pathlib
SRC = 'https://s3.amazonaws.com/media.guidebook.com/service/guide_bundle_data/SPUoRqaywLZDAjQrtYzgVCJK8IFPs8sj9grAEuLR.json'
PAGE = pathlib.Path(__file__).resolve().parent.parent / 'index.html'

# level id, title, short name, x, y (panel position on the canvas)
LEVELS = [
 ('nh', 'National Harbor rooms (top floor)', 'National Harbor', 230, 0),
 ('ball', 'Ballroom level', 'Ballroom level', 0, 270),
 ('lobby', 'Lobby level', 'Lobby', 0, 820),
 ('atrium', 'Lower Atrium & Exhibition Hall', 'Lower Atrium', 260, 820),
]
STACK = (0, 0)  # where the "how the floors connect" diagram goes

# level, MAGFest name, hotel room, kind, [Guidebook location substrings], x, y, w, h   (level-local units)
# Rooms with no MAGFest use keep their hotel name and kind 'idle' so the building still reads right.
ROOMS = [
 # ---- National Harbor conference rooms (above the Chesapeake rooms)
 ('nh','PF Freeplay 2','NH 15','gaming',['National Harbor 15'],33,17,15,21),
 ('nh','PF Freeplay 1','NH 14','gaming',['National Harbor 14'],48,17,27,21),
 ('nh','MAGPIE Nest','NH 8','panels',['National Harbor 8'],93,17,27,21),
 ('nh','Role-playing games','NH 6/7','gaming',['National Harbor 6/7'],120,17,78,21),
 ('nh','Pathfinder & Starfinder Society','NH 12/13','gaming',['National Harbor 12/13'],33,58,72,45),
 ('nh','D&D & MAGScouts','NH 4/5','gaming',['National Harbor 4/5'],128,58,70,45),
 ('nh','Simulations','NH 10/11','gaming',['National Harbor 10/11'],33,110,72,62),
 ('nh','CCG','NH 2/3','gaming',['National Harbor 2/3'],128,110,70,62),
 ('nh','Werewolf','NH 9','gaming',['National Harbor 9'],33,182,30,18),
 ('nh','NH 1','','idle',[],168,182,30,18),
 # ---- Ballroom level: convention center (Maryland | Chesapeake | Potomac)
 ('ball','XP Stage','Maryland Foyer','music',['XP Stage','Xpansion Pack'],22,40,36,150),
 ('ball','Maryland 1–6','','idle',[],65,22,25,183),
 ('ball','LAN','Maryland B/D','gaming',['LAN (','LAN - '],90,22,112,91),
 ('ball','LAN','Maryland A','gaming',['LAN (','LAN - '],90,113,56,92),
 ('ball','Museum & Retro Arcade','Maryland C','gaming',['Museum'],146,113,56,92),
 ('ball','Chesapeake J–L','','idle',[],233,15,77,40),
 ('ball','Chesapeake G–I','','idle',[],233,60,77,40),
 ('ball','VR Zone','Chesapeake D/E/F','gaming',['VRZone'],233,105,77,40),
 ('ball','Panels 4','Chesapeake A/B/C','panels',['Panels 4 ('],233,150,77,40),
 ('ball','Ches. 12','','idle',[],330,15,22,40),
 ('ball','Panels 7','Chesapeake 10/11','panels',['Panels 7 ('],353,15,47,40),
 ('ball','Panels 6','Chesapeake 7/8/9','panels',['Panels 6 ('],330,60,70,40),
 ('ball','magFAST','Chesapeake 4/5/6','gaming',['magFAST'],330,105,70,40),
 ('ball','Panels 5','Chesapeake 1/2/3','panels',['Panels 5 ('],330,150,70,40),
 ('ball','Potomac stage','','idle',[],413,48,30,150),
 ('ball','Main Concerts','Potomac Ballroom A–D','music',['Potomac Ballroom'],445,40,210,158),
 ('ball','Potomac 3–6','','idle',[],657,40,33,105),
 ('ball','Rock Island merch','Potomac 1/2','shopping',['Rock Island'],657,146,33,52),
 ('ball','Badge pickup (Fri–Sun)','Maryland reg desk C','services',['Maryland Ballroom Desk C'],120,212,80,14),
 ('ball','Promo tables & VRChat','Pre-function','other',['Promo Tables','VRChat'],210,212,76,14),
 ('ball','Info Desk','Potomac Coat Check','services',['Info Desk'],352,212,48,14),
 ('ball','Chipspace','Potomac Foyer','music',['Chipspace'],470,212,170,14),
 # ---- Ballroom level: hotel wing (south of the convention center)
 ('ball','Fort Washington','','idle',[],125,322,45,34),
 ('ball','Jam Clinic','Annapolis 2/3/4','music',['Jam Clinic'],175,326,73,30),
 ('ball','Soapbox','Annapolis 1','panels',['Soapbox'],248,326,25,30),
 ('ball','First Aid','Camellia 1/2','services',['First Aid'],462,318,22,28),
 ('ball','Security','Camellia 3/4','services',['Security ('],485,318,22,28),
 ('ball','Quiet Room','Azalea 3','services',['Quiet Room'],515,324,22,27),
 ('ball','STOPS','Azalea 2','services',['STOPS'],537,324,20,27),
 ('ball','Azalea 1','','idle',[],557,324,20,27),
 ('ball','Presidential','','idle',[],588,328,40,18),
 ('ball','Panels 3','Baltimore 1/2','panels',['Panels 3 ('],150,381,48,28),
 ('ball','Panels 2','Baltimore 3/4/5','panels',['Panels 2 ('],150,409,48,43),
 ('ball','Woodrow Wilson B','','idle',[],203,379,47,19),
 ('ball','Orchestra panels','Woodrow Wilson C','music',['Woodrow Wilson Ballroom C'],203,398,47,18),
 ('ball','Orchestra workshop','Woodrow Wilson D','music',['Woodrow Wilson Ballroom D'],203,416,47,19),
 ('ball','Arena','Woodrow Wilson A','panels',['Arena ('],250,379,56,56),
 ('ball','Panels 1','Cherry Blossom Ballroom','panels',['Panels 1 ('],310,386,73,60),
 ('ball','Zombie Tag','Magnolia 3','gaming',['Zombie Tag'],378,470,18,24),
 ('ball','LARP 2','Magnolia 2','gaming',['LARP 2'],396,470,18,24),
 ('ball','LARP 1','Magnolia 1','gaming',['LARP 1'],414,470,18,24),
 ('ball','Gazebo','','idle',[],455,420,20,20),
 # ---- Lobby level (schematic)
 ('lobby','Hotel check-in','','other',[],20,50,60,40),
 ('lobby','Belvedere Lobby Bar','','music',['Belvedere'],100,55,60,30),
 ('lobby','Relâche Spa','','idle',[],160,8,46,22),
 ('lobby','Bell services','','idle',[],20,104,44,14),
 ('lobby','Main entrance','','idle',[],80,128,60,12),
 # ---- Lower atrium level: exhibition hall (A west ... E east), concourse, atrium, Eastern Shore, RiverView
 ('atrium','Consoles','Expo Hall A','gaming',['(Expo Hall A)'],0,0,88,150),
 ('atrium','Marketplace','Expo Hall B','shopping',['Marketplace'],90,0,88,150),
 ('atrium','Indie Games','Expo Hall C','gaming',['Indie Games (','Indie Hall'],180,0,88,126),
 ('atrium','Charity','Hall C front','shopping',['Charity'],180,128,88,22),
 ('atrium','Arcade','Expo Hall D','gaming',['(Expo Hall D)'],270,0,88,150),
 ('atrium','Registration','Expo Hall E · studio photoshoots','services',['Registration (Expo Hall E)','Studio Photoshoots'],360,0,88,96),
 ('atrium','MAGFest Merch','Expo Hall E','shopping',['MAGFest Merch'],360,98,88,24),
 ('atrium','Accessibility','Hall E reg desk','services',['Accessibility'],360,124,88,26),
 ('atrium','Cosplay HQ','Exhibit Hall coat check','services',['Cosplay HQ'],196,160,64,12),
 ('atrium','Lockers','Outside Expo Hall E','services',['Lockers'],376,160,62,12),
 ('atrium','Key Provisions','','idle',[],212,198,44,14),
 ('atrium','Cosplay fountain','Atrium fountain','services',['Fountain'],290,232,64,40),
 ('atrium','Makerspace Classroom 1','Eastern Shore 1','panels',['Eastern Shore 1'],205,332,40,28),
 ('atrium','Makerspace social & Paint and Take','Eastern Shore 2','panels',['Eastern Shore 2'],247,332,44,28),
 ('atrium','Makerspace Classroom 2','Eastern Shore 3','panels',['Eastern Shore 3'],293,332,40,28),
 ('atrium','Tabletop: MITS Indie Showcase','RiverView 4/5','gaming',['RiverView Ballroom 4/5'],560,205,78,26),
 ('atrium','Tabletop tournaments','RiverView 2/3','gaming',['RiverView Ballroom 2/3'],524,236,78,26),
 ('atrium','Tabletop panels','RiverView 1','panels',['RiverView Ballroom 1)'],522,268,36,24),
 ('atrium','Tabletop freeplay','RiverView A/B','gaming',['Riverview Ballroom A,B'],562,268,78,38),
]
# Floor slabs under the rooms (level-local); the gaps between rooms are the walkways.
FLOORS = [
 ('nh',25,10,180,198),('nh',95,200,60,28),
 ('ball',15,10,715,235),('ball',300,232,100,82),('ball',125,310,505,192),
 ('lobby',0,0,220,124),
 ('atrium',-6,-6,460,192),('atrium',200,186,250,136),('atrium',200,322,138,44),('atrium',450,244,72,14),('atrium',515,198,130,114),
]
# Markers (level-local). wc restroom, ev elevator, es escalators.
# An elevator/escalator with a list of levels shows where it goes and can be tapped to jump there.
MARKS = [
 ('ev','nh',50,214,['ball','lobby','atrium']),('es','nh',125,220,['ball']),('wc','nh',68,201,None),('wc','nh',155,201,None),
 ('es','ball',300,198,['nh']),('ev','ball',250,238,['nh','lobby','atrium']),('wc','ball',190,238,None),('wc','ball',425,238,None),
 ('es','ball',350,250,['lobby','atrium']),('es','ball',350,290,['lobby','atrium']),
 ('ev','ball',291,368,['lobby','atrium']),('es','ball',420,370,['lobby','atrium']),('es','ball',470,470,['lobby','atrium']),
 ('wc','ball',138,372,None),('wc','ball',440,345,None),('wc','ball',350,470,None),
 ('es','lobby',40,16,['ball']),('es','lobby',200,50,['atrium']),('es','lobby',200,98,['atrium']),
 ('ev','lobby',132,14,['nh','ball','atrium']),('ev','lobby',96,112,['ball','atrium']),('wc','lobby',180,112,None),
 ('ev','atrium',140,180,['ball','lobby','nh']),('es','atrium',300,180,['ball','lobby']),('wc','atrium',90,180,None),('wc','atrium',350,180,None),
 ('es','atrium',220,300,['lobby','ball']),('es','atrium',430,300,['lobby','ball']),('ev','atrium',210,226,['lobby','ball']),('wc','atrium',420,226,None),
]
# Labels that aren't rooms (level-local): text, x, y
NOTES = [
 ('ball','↑ Convention center',20,6),('ball','Hotel ballroom wing ↓',300,320),('ball','Pre-function',24,233),
 ('lobby','Open to the atrium below →',112,46),
 ('atrium','Concourse',10,166),('atrium','Lower Atrium',360,200),('atrium','Eastern Shore',205,328),
 ('atrium','Outdoor walk to RiverView →',452,240),('atrium','RiverView Ballroom (approximate)',515,194),
]
# Getting between floors: rows of the stack diagram (top floor first) and the routes drawn across them.
ROUTES = [
 ('National Harbor escalators', ['nh', 'ball']),
 ('Convention center escalators (by the Info Desk)', ['ball', 'lobby', 'atrium']),
 ('Hotel escalators (Cherry Blossom & Camellia)', ['ball', 'lobby', 'atrium']),
 ('Elevators', ['nh', 'ball', 'lobby', 'atrium']),
]

TITLE = 22
off = {l[0]: (l[3], l[4] + TITLE) for l in LEVELS}
mx = lambda lv, x, y: [round(x + off[lv][0], 1), round(y + off[lv][1], 1)]
rooms = [[lv, n, sub, k, q, *mx(lv, x, y), w, h] for lv, n, sub, k, q, x, y, w, h in ROOMS]
floors = [[*mx(lv, x, y), w, h] for lv, x, y, w, h in FLOORS]
marks = [[k, *mx(lv, x, y), to or []] for k, lv, x, y, to in MARKS]
notes = [[t, *mx(lv, x, y)] for lv, t, x, y in NOTES]
levels = []
for lv, title, short, x, y in LEVELS:
    fl = [mx(l, fx, fy) + [fw, fh] for l, fx, fy, fw, fh in FLOORS if l == lv]
    x0 = min(min(f[0] for f in fl), x); y0 = y
    levels.append([lv, title, round(x0, 1), y0, round(max(f[0] + f[2] for f in fl) - x0, 1), round(max(f[1] + f[3] for f in fl) - y0, 1), short])

for i, a in enumerate(rooms):
    for b in rooms[i+1:]:
        if a[0] == b[0] and a[5] < b[5]+b[7] and b[5] < a[5]+a[7] and a[6] < b[6]+b[8] and b[6] < a[6]+a[8]: print('OVERLAP', a[1], '/', b[1])

data = 'const MAP = ' + json.dumps({'levels': levels, 'rooms': rooms, 'floors': floors, 'marks': marks, 'notes': notes,
    'stack': {'x': STACK[0], 'y': STACK[1], 'routes': ROUTES}}, ensure_ascii=False, separators=(',', ':')) + ';'
page = PAGE.read_text()
page, n = re.subn(r'const MAP = \{.*?\};', lambda m: data, page, count=1, flags=re.S)
assert n == 1, 'MAP constant not found in index.html'
PAGE.write_text(page)

d = json.load(urllib.request.urlopen(SRC))
for l in sorted(x['name'] for x in d['guidebook_location']):
    hits = sorted({r[1] for r in rooms if any(s.lower() in l.lower() for s in r[4])})
    if len(hits) != 1: print('  LOCATION', hits or 'not on map', '<-', l)
print('ok', len(rooms), 'rooms')
