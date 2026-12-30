# Venue map for index.html, laid out from Gaylord National's own floor plans:
#   - convention center ballroom level + National Harbor rooms: the top-down "Floor Plans, Key Locations" sheet
#     (https://ecs.confex.com/ecs/f/dizthyxljfdd)
#   - hotel ballroom wing + exhibition hall: Gaylord's convention center sheet, rotated to match
#     (https://hfsa.org/sites/default/files/2022-09/ASM2022_National_Gaylord_Map_Final_Program.pdf)
#   - lobby / lower atrium: Gaylord overview map (schematic); RiverView Ballroom is approximate (no public plan).
# North = the convention center, river to the east. Compact and grid-aligned, not to scale.
# MAGFest uses of each room come from the 2027 Guidebook location names.
#
# Edit the tables below, then run:  python3 tools/map_layout.py
# It rewrites the MAP constant in index.html and warns about overlapping rooms and about
# Guidebook locations that match no room (or more than one).
import json, re, urllib.request, pathlib
SRC = 'https://s3.amazonaws.com/media.guidebook.com/service/guide_bundle_data/SPUoRqaywLZDAjQrtYzgVCJK8IFPs8sj9grAEuLR.json'
PAGE = pathlib.Path(__file__).resolve().parent.parent / 'index.html'

# level id, title, short name, scale, plan x offset, plan y offset (top floor first).
# All floors are drawn on one 10-unit grid in shared building coordinates (scale 1, no offset), so a lift or
# escalator sits at the same point on every floor it serves and the map draws it as a straight vertical line.
# Layouts are compact and grid-aligned rather than exact; relative positions follow Gaylord's plans.
LEVELS = [
 ('nh', 'National Harbor', 'National Harbor', 1, 0, 0),
 ('ball', 'Ballroom level', 'Ballroom level', 1, 0, 0),
 ('lobby', 'Lobby', 'Lobby', 1, 0, 0),
 ('atrium', 'Lower Atrium & Exhibition Hall', 'Lower Atrium', 1, 0, 0),
]

# level, MAGFest name, hotel room, kind, [Guidebook location substrings], x, y, w, h
# Rooms with no MAGFest use keep their hotel name and kind 'idle' so the building still reads right.
ROOMS = [
 # ---- National Harbor conference rooms (directly above the Chesapeake rooms)
 ('nh','Pathfinder Freeplay 2','National Harbor 15','gaming',['National Harbor 15'],205,10,25,20),
 ('nh','Pathfinder Freeplay 1','National Harbor 14','gaming',['National Harbor 14'],230,10,40,20),
 ('nh','MAGPIE Nest','National Harbor 8','panels',['National Harbor 8'],290,10,25,20),
 ('nh','Role-Playing Games & D&D','National Harbor 6/7','gaming',['National Harbor 6/7'],315,10,45,20),
 ('nh','Pathfinder & Starfinder Society','National Harbor 12/13','gaming',['National Harbor 12/13'],205,40,65,45),
 ('nh','D&D Adventurers League & MAGScouts','National Harbor 4/5','gaming',['National Harbor 4/5'],290,40,70,45),
 ('nh','Simulations','National Harbor 10/11','gaming',['National Harbor 10/11'],205,95,65,60),
 ('nh','Tabletop CCG','National Harbor 2/3','gaming',['National Harbor 2/3'],290,95,70,60),
 ('nh','Deception Games: Werewolf','National Harbor 9','gaming',['National Harbor 9'],205,165,45,20),
 ('nh','National Harbor 1','','idle',[],320,165,40,20),
 # ---- Ballroom level: convention center (Maryland | Chesapeake | Potomac), pre-function along the south
 ('ball','Xpansion Pack (XP) Stage','Maryland Foyer','music',['XP Stage','Xpansion Pack'],0,10,30,180),
 ('ball','Maryland 1–6','','idle',[],30,10,20,180),
 ('ball','LAN','Maryland B/D','gaming',['LAN (','LAN - '],50,10,150,90),
 ('ball','LAN','Maryland A','gaming',['LAN (','LAN - '],50,100,75,90),
 ('ball','Museum & Retro Arcade','Maryland C','gaming',['Museum'],125,100,75,90),
 ('ball','Chesapeake J/K/L','','idle',[],210,10,70,40),
 ('ball','Chesapeake G/H/I','','idle',[],210,55,70,40),
 ('ball','VR Zone','Chesapeake D/E/F','gaming',['VRZone'],210,100,70,40),
 ('ball','Panels 4','Chesapeake A/B/C','panels',['Panels 4 ('],210,145,70,40),
 ('ball','Chesapeake 12','','idle',[],290,10,20,40),
 ('ball','Panels 7','Chesapeake 10/11','panels',['Panels 7 ('],310,10,50,40),
 ('ball','Panels 6','Chesapeake 7/8/9','panels',['Panels 6 ('],290,55,70,40),
 ('ball','magFAST','Chesapeake 4/5/6','gaming',['magFAST'],290,100,70,40),
 ('ball','Panels 5','Chesapeake 1/2/3','panels',['Panels 5 ('],290,145,70,40),
 ('ball','Potomac stage','','idle',[],370,20,20,160),
 ('ball','Main Concerts','Potomac Ballroom','music',['Potomac Ballroom'],390,10,180,180),
 ('ball','Potomac 3–6','','idle',[],570,10,30,110),
 ('ball','Rock Island Performer Merch','Potomac 1/2','shopping',['Rock Island'],570,120,30,70),
 ('ball','Registration','Maryland Ballroom Desk C','services',['Maryland Ballroom Desk C'],40,200,80,15),
 ('ball','Promo Tables & VRChat','Pre-function space','other',['Promo Tables','VRChat'],130,200,80,15),
 ('ball','Attendee Services / Info Desk','Potomac Coat Check','services',['Info Desk'],290,200,60,15),
 ('ball','Chipspace','Potomac Foyer','music',['Chipspace'],390,200,180,15),
 # ---- Ballroom level: hotel wing (south of the convention center, through the corridor)
 ('ball','Fort Washington Boardroom','','idle',[],0,270,40,30),
 ('ball','Jam Clinic','Annapolis 2/3/4','music',['Jam Clinic'],45,270,75,30),
 ('ball','Soapbox','Annapolis 1','panels',['Soapbox'],120,270,25,30),
 ('ball','First Aid','Camellia 1/2','services',['First Aid'],155,270,30,30),
 ('ball','Security','Camellia 3/4','services',['Security ('],185,270,30,30),
 ('ball','Quiet Room','Azalea 3','services',['Quiet Room'],225,270,30,30),
 ('ball','STOPS','Azalea 2','services',['STOPS'],255,270,25,30),
 ('ball','Azalea 1','','idle',[],280,270,25,30),
 ('ball','Presidential Boardroom','','idle',[],315,270,40,30),
 ('ball','Panels 3','Baltimore 1/2','panels',['Panels 3 ('],0,315,50,30),
 ('ball','Panels 2','Baltimore 3/4/5','panels',['Panels 2 ('],0,345,50,40),
 ('ball','WW B','','idle',[],60,315,50,20),
 ('ball','Orchestra Panel Room','Woodrow Wilson C','music',['Woodrow Wilson Ballroom C'],60,335,50,20),
 ('ball','Orchestra Workshop Room','Woodrow Wilson D','music',['Woodrow Wilson Ballroom D'],60,355,50,30),
 ('ball','Arena','Woodrow Wilson A','panels',['Arena ('],110,315,60,70),
 ('ball','Panels 1','Cherry Blossom Ballroom','panels',['Panels 1 ('],180,315,80,70),
 ('ball','Gazebo','','idle',[],300,315,20,20),
 ('ball','Zombie Tag','Magnolia 3','gaming',['Zombie Tag'],280,350,25,30),
 ('ball','LARP 2','Magnolia 2','gaming',['LARP 2'],305,350,25,30),
 ('ball','LARP 1','Magnolia 1','gaming',['LARP 1'],330,350,25,30),
 # ---- Lobby (under the hotel wing)
 ('lobby','Hotel check-in','','other',[],210,280,60,40),
 ('lobby','Bell services','','idle',[],210,330,50,15),
 ('lobby','Belvedere Lobby Bar','','music',['Belvedere'],300,300,90,30),
 ('lobby','Relâche Spa','','idle',[],330,250,70,25),
 ('lobby','Main entrance','','idle',[],290,360,80,15),
 # ---- Lower atrium level: exhibition hall (A west ... E east) under the convention center, then the atrium
 ('atrium','Consoles','Expo Hall A','gaming',['(Expo Hall A)'],0,0,110,150),
 ('atrium','Marketplace','Expo Hall B','shopping',['Marketplace'],115,0,110,150),
 ('atrium','Indie Games & Indie Hall','Expo Hall C','gaming',['Indie Games (','Indie Hall'],230,0,110,120),
 ('atrium','Charity','Expo Hall C front','shopping',['Charity'],230,125,110,25),
 ('atrium','Arcade','Expo Hall D','gaming',['(Expo Hall D)'],345,0,110,150),
 ('atrium','Registration','Expo Hall E · also Cosplay Studio Photoshoots','services',['Registration (Expo Hall E)','Studio Photoshoots'],460,0,110,90),
 ('atrium','MAGFest Merch','Expo Hall E','shopping',['MAGFest Merch'],460,95,110,25),
 ('atrium','Accessibility Services','Expo Hall E Reg Desk','services',['Accessibility'],460,125,110,25),
 ('atrium','Cosplay HQ: Repair & Prop Check','Exhibit Hall Coat Check','services',['Cosplay HQ'],290,165,80,15),
 ('atrium','Lockers','Outside Expo Hall E','services',['Lockers'],470,165,80,15),
 ('atrium','Key Provisions','','idle',[],210,300,50,15),
 ('atrium','Cosplay Fountain Photoshoots','Atrium','services',['Fountain'],320,280,60,40),
 ('atrium','Makerspace Classroom 1','Eastern Shore 1','panels',['Eastern Shore 1'],205,390,45,30),
 ('atrium','Makerspace Social Space & Paint and Take','Eastern Shore 2','panels',['Eastern Shore 2'],255,390,45,30),
 ('atrium','Makerspace Classroom 2','Eastern Shore 3','panels',['Eastern Shore 3'],305,390,45,30),
 ('atrium','Tabletop: MITS Indie Showcase','RiverView Ballroom 4/5','gaming',['RiverView Ballroom 4/5'],480,260,90,25),
 ('atrium','Tabletop Tournaments 1 & 2','RiverView Ballroom 2/3','gaming',['RiverView Ballroom 2/3'],450,295,90,25),
 ('atrium','Tabletop Panels & Discussions','RiverView Ballroom 1','panels',['RiverView Ballroom 1)'],450,330,40,30),
 ('atrium','Tabletop Freeplay','RiverView Ballroom A/B','gaming',['Riverview Ballroom A,B'],500,330,70,30),
]
# Floor slabs under the rooms; the gaps between rooms are the walkways.
FLOORS = [
 ('nh',195,0,175,222),
 ('ball',-10,0,620,225),('ball',-10,225,375,165),
 ('lobby',200,235,210,150),
 ('atrium',-10,-10,590,225),('atrium',200,215,210,165),('atrium',200,380,155,45),('atrium',410,300,30,15),('atrium',440,250,140,120),
]
RESTROOMS = [
 ('nh',280,175),('nh',300,207),
 ('ball',20,207),('ball',370,207),('ball',150,305),('ball',335,330),
 ('lobby',390,345),
 ('atrium',100,185),('atrium',430,185),('atrium',390,360),
]
# Escalators: kind, plan x, y, floors served. Drawn as one vertical line through those floors.
# Placement follows MAGFest's 2026 poster map (super.magfest.org Super_2026_Map_FINAL): no escalator spans more than one floor pair.
LINKS = [
 ('es', 230, 207, ['nh', 'ball']),       # pre-function by Promo Tables, south of Panels 4
 ('es', 280, 207, ['nh', 'ball']),       # pre-function by the Info Desk
 ('es', 215, 255, ['ball', 'lobby']),    # corridor by Security -> lobby above Hotel check-in
 ('es', 290, 250, ['ball', 'lobby']),    # by Quiet Room -> Mezzanine
 ('es', 405, 245, ['lobby', 'atrium']),  # Mezzanine past the Spa -> expo concourse
 ('es', 300, 270, ['lobby', 'atrium']),  # by Belvedere -> atrium north of the fountain
 ('es', 280, 300, ['lobby', 'atrium']),  # south of Hotel check-in -> by Key Provisions
]
# Labels that aren't rooms: level, text, x, y
NOTES = [
   ('atrium','RiverView (approximate)',510,246),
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
