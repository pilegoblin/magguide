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

# level id, title, short name, scale, plan x offset, plan y offset (top floor first).
# Each floor's local drawing is scaled/shifted into one building plan, so a lift or escalator sits at the
# same plan point on every floor it serves and the map can draw it as a straight vertical line.
LEVELS = [
 ('nh', 'National Harbor', 'National Harbor', 1, 200, -2),     # sits over the Chesapeake rooms
 ('ball', 'Ballroom level', 'Ballroom level', 1, 0, 0),
 ('lobby', 'Lobby', 'Lobby', 1.5, 300, 300),                   # under the hotel ballroom wing
 ('atrium', 'Lower Atrium & Exhibition Hall', 'Lower Atrium', 1.5, 40, 10),  # exhibition hall under the convention center
]

# level, MAGFest name, hotel room, kind, [Guidebook location substrings], x, y, w, h   (level-local units)
# Rooms with no MAGFest use keep their hotel name and kind 'idle' so the building still reads right.
ROOMS = [
 # ---- National Harbor conference rooms (above the Chesapeake rooms)
 ('nh','Pathfinder Freeplay 2','National Harbor 15','gaming',['National Harbor 15'],33,17,15,21),
 ('nh','Pathfinder Freeplay 1','National Harbor 14','gaming',['National Harbor 14'],48,17,27,21),
 ('nh','MAGPIE Nest','National Harbor 8','panels',['National Harbor 8'],93,17,27,21),
 ('nh','Role-Playing Games & D&D','National Harbor 6/7','gaming',['National Harbor 6/7'],120,17,78,21),
 ('nh','Pathfinder & Starfinder Society','National Harbor 12/13','gaming',['National Harbor 12/13'],33,58,72,45),
 ('nh','D&D Adventurers League & MAGScouts','National Harbor 4/5','gaming',['National Harbor 4/5'],128,58,70,45),
 ('nh','Simulations','National Harbor 10/11','gaming',['National Harbor 10/11'],33,110,72,62),
 ('nh','Tabletop CCG','National Harbor 2/3','gaming',['National Harbor 2/3'],128,110,70,62),
 ('nh','Deception Games: Werewolf','National Harbor 9','gaming',['National Harbor 9'],33,182,30,18),
 ('nh','National Harbor 1','','idle',[],168,182,30,18),
 # ---- Ballroom level: convention center (Maryland | Chesapeake | Potomac)
 ('ball','Xpansion Pack (XP) Stage','Maryland Foyer','music',['XP Stage','Xpansion Pack'],22,40,36,150),
 ('ball','Maryland 1–6','','idle',[],65,22,25,183),
 ('ball','LAN','Maryland B/D','gaming',['LAN (','LAN - '],90,22,112,91),
 ('ball','LAN','Maryland A','gaming',['LAN (','LAN - '],90,113,56,92),
 ('ball','Museum & Retro Arcade','Maryland C','gaming',['Museum'],146,113,56,92),
 ('ball','Chesapeake J/K/L','','idle',[],233,15,77,40),
 ('ball','Chesapeake G/H/I','','idle',[],233,60,77,40),
 ('ball','VR Zone','Chesapeake D/E/F','gaming',['VRZone'],233,105,77,40),
 ('ball','Panels 4','Chesapeake A/B/C','panels',['Panels 4 ('],233,150,77,40),
 ('ball','Chesapeake 12','','idle',[],330,15,22,40),
 ('ball','Panels 7','Chesapeake 10/11','panels',['Panels 7 ('],353,15,47,40),
 ('ball','Panels 6','Chesapeake 7/8/9','panels',['Panels 6 ('],330,60,70,40),
 ('ball','magFAST','Chesapeake 4/5/6','gaming',['magFAST'],330,105,70,40),
 ('ball','Panels 5','Chesapeake 1/2/3','panels',['Panels 5 ('],330,150,70,40),
 ('ball','Potomac stage','','idle',[],413,48,30,150),
 ('ball','Main Concerts','Potomac Ballroom','music',['Potomac Ballroom'],445,40,210,158),
 ('ball','Potomac 3–6','','idle',[],657,40,33,105),
 ('ball','Rock Island Performer Merch','Potomac 1/2','shopping',['Rock Island'],657,146,33,52),
 ('ball','Registration','Maryland Ballroom Desk C','services',['Maryland Ballroom Desk C'],120,212,80,14),
 ('ball','Promo Tables & VRChat','Pre-function space','other',['Promo Tables','VRChat'],210,212,76,14),
 ('ball','Attendee Services / Info Desk','Potomac Coat Check','services',['Info Desk'],352,212,48,14),
 ('ball','Chipspace','Potomac Foyer','music',['Chipspace'],470,212,170,14),
 # ---- Ballroom level: hotel wing (south of the convention center)
 ('ball','Fort Washington Boardroom','','idle',[],125,322,45,34),
 ('ball','Jam Clinic','Annapolis 2/3/4','music',['Jam Clinic'],175,326,73,30),
 ('ball','Soapbox','Annapolis 1','panels',['Soapbox'],248,326,25,30),
 ('ball','First Aid','Camellia 1/2','services',['First Aid'],462,318,22,28),
 ('ball','Security','Camellia 3/4','services',['Security ('],485,318,22,28),
 ('ball','Quiet Room','Azalea 3','services',['Quiet Room'],515,324,22,27),
 ('ball','STOPS','Azalea 2','services',['STOPS'],537,324,20,27),
 ('ball','Azalea 1','','idle',[],557,324,20,27),
 ('ball','Presidential Boardroom','','idle',[],588,328,40,18),
 ('ball','Panels 3','Baltimore 1/2','panels',['Panels 3 ('],150,381,48,28),
 ('ball','Panels 2','Baltimore 3/4/5','panels',['Panels 2 ('],150,409,48,43),
 ('ball','WW B','','idle',[],203,379,47,19),
 ('ball','Orchestra Panel Room','Woodrow Wilson C','music',['Woodrow Wilson Ballroom C'],203,398,47,18),
 ('ball','Orchestra Workshop Room','Woodrow Wilson D','music',['Woodrow Wilson Ballroom D'],203,416,47,19),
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
 ('atrium','Indie Games & Indie Hall','Expo Hall C','gaming',['Indie Games (','Indie Hall'],180,0,88,126),
 ('atrium','Charity','Hall C front','shopping',['Charity'],180,128,88,22),
 ('atrium','Arcade','Expo Hall D','gaming',['(Expo Hall D)'],270,0,88,150),
 ('atrium','Registration','Expo Hall E · also Cosplay Studio Photoshoots','services',['Registration (Expo Hall E)','Studio Photoshoots'],360,0,88,96),
 ('atrium','MAGFest Merch','Expo Hall E','shopping',['MAGFest Merch'],360,98,88,24),
 ('atrium','Accessibility Services','Expo Hall E Reg Desk','services',['Accessibility'],360,124,88,26),
 ('atrium','Cosplay HQ: Repair & Prop Check','Exhibit Hall Coat Check','services',['Cosplay HQ'],196,160,64,12),
 ('atrium','Lockers','Outside Expo Hall E','services',['Lockers'],376,160,62,12),
 ('atrium','Key Provisions','','idle',[],230,200,44,14),
 ('atrium','Cosplay Fountain Photoshoots','Atrium','services',['Fountain'],290,232,64,40),
 ('atrium','Makerspace Classroom 1','Eastern Shore 1','panels',['Eastern Shore 1'],205,332,40,28),
 ('atrium','Makerspace Social Space & Paint and Take','Eastern Shore 2','panels',['Eastern Shore 2'],247,332,44,28),
 ('atrium','Makerspace Classroom 2','Eastern Shore 3','panels',['Eastern Shore 3'],293,332,40,28),
 ('atrium','Tabletop: MITS Indie Showcase','RiverView Ballroom 4/5','gaming',['RiverView Ballroom 4/5'],560,205,78,26),
 ('atrium','Tabletop Tournaments 1 & 2','RiverView Ballroom 2/3','gaming',['RiverView Ballroom 2/3'],524,236,78,26),
 ('atrium','Tabletop Panels & Discussions','RiverView Ballroom 1','panels',['RiverView Ballroom 1)'],522,268,36,24),
 ('atrium','Tabletop Freeplay','RiverView Ballroom A/B','gaming',['Riverview Ballroom A,B'],562,268,78,38),
]
# Floor slabs under the rooms (level-local); the gaps between rooms are the walkways.
FLOORS = [
 ('nh',25,10,180,198),('nh',95,200,60,28),
 ('ball',15,10,715,235),('ball',300,232,100,82),('ball',125,310,505,192),
 ('lobby',0,0,220,124),
 ('atrium',-6,-6,460,192),('atrium',200,186,250,136),('atrium',200,322,138,44),('atrium',450,244,72,14),('atrium',515,198,130,114),
]
# Restrooms (level-local)
RESTROOMS = [
 ('nh',68,201),('nh',155,201),
 ('ball',190,238),('ball',425,238),('ball',138,372),('ball',440,345),('ball',350,470),
 ('lobby',180,112),
 ('atrium',90,180),('atrium',420,180),('atrium',420,226),
]
# Escalators and elevators: kind, building-plan x, y, floors served. Drawn as one vertical line through those floors.
LINKS = [
 ('es', 325, 218, ['nh', 'ball']),             # National Harbor escalators
 ('ev', 278, 203, ['nh', 'ball']),             # National Harbor elevator
 ('es', 350, 305, ['ball', 'lobby', 'atrium']),  # convention center escalators by the Info Desk
 ('ev', 250, 240, ['ball', 'atrium']),         # exhibition hall elevator
 ('es', 400, 450, ['ball', 'lobby', 'atrium']),  # hotel escalators by Cherry Blossom
 ('es', 470, 470, ['ball', 'lobby', 'atrium']),  # hotel escalators by Magnolia
 ('ev', 600, 400, ['ball', 'lobby', 'atrium']),  # hotel elevators
]

# Labels that aren't rooms (level-local): text, x, y
NOTES = [
 ('ball','Convention center',20,6),('ball','Hotel wing',140,316),
 
 ('atrium','Concourse',10,166),('atrium','Lower Atrium',360,200),('atrium','Eastern Shore',205,328),
 ('atrium','To RiverView →',470,240),('atrium','RiverView Ballroom (approximate)',515,194),
]
L = {l[0]: l for l in LEVELS}
plan = lambda lv, x, y: (x * L[lv][3] + L[lv][4], y * L[lv][3] + L[lv][5])
inside = lambda px, py, r: r[0] <= px <= r[0] + r[2] and r[1] <= py <= r[1] + r[3]
# every lift/escalator point must be on a floor slab of each floor it serves, and not inside a room
for k, px, py, lvs in LINKS:
    for lv in lvs:
        slabs = [(*plan(lv, x, y), w * L[lv][3], h * L[lv][3]) for l, x, y, w, h in FLOORS if l == lv]
        rms = [(n, *plan(lv, x, y), w * L[lv][3], h * L[lv][3]) for l, n, _, _, _, x, y, w, h in ROOMS if l == lv]
        if not any(inside(px, py, r) for r in slabs): print('LINK OFF FLOOR', k, px, py, lv)
        for n, *r in rms:
            if inside(px, py, r): print('LINK IN ROOM', k, px, py, lv, n)
rooms = [list(r) for r in ROOMS]
for i, a in enumerate(rooms):
    for b in rooms[i+1:]:
        if a[0] == b[0] and a[5] < b[5]+b[7] and b[5] < a[5]+a[7] and a[6] < b[6]+b[8] and b[6] < a[6]+a[8]: print('OVERLAP', a[1], '/', b[1])

data = 'const MAP = ' + json.dumps({'levels': LEVELS, 'rooms': ROOMS, 'floors': FLOORS, 'restrooms': RESTROOMS, 'links': LINKS, 'notes': NOTES},
    ensure_ascii=False, separators=(',', ':')) + ';'
page = PAGE.read_text()
page, n = re.subn(r'const MAP = \{.*?\};', lambda m: data, page, count=1, flags=re.S)
assert n == 1, 'MAP constant not found in index.html'
PAGE.write_text(page)

d = json.load(urllib.request.urlopen(SRC))
for l in sorted(x['name'] for x in d['guidebook_location']):
    hits = sorted({r[1] for r in rooms if any(s.lower() in l.lower() for s in r[4])})
    if len(hits) != 1: print('  LOCATION', hits or 'not on map', '<-', l)
print('ok', len(rooms), 'rooms')
