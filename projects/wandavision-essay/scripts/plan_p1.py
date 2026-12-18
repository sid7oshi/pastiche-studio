"""STAY TUNED, Part 1: THE RESET. VO = Gato's clone, take A (Knock On/vo/wv/takes/gato_p1_A.mp3 → audio/vo_p1.wav).
VO times below are seconds in that file (word map: Knock On/vo/wv/gato_p1_A_words.json)."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from build import build

ORANGE = '#FF9F0A'
BEE = {'crop': [160, 0, 1360, 1020], 'ep': 2}          # recap upload: keep the reactor cam out of frame
GL43 = {'crop': [240, 0, 1440, 1080]}                    # gato_link 4:3 sections
TITLE_SUB = 'WandaVision and the history of American television'

plan = [
    ('sync', 'wv_ep8_sitcom', 0.2, 3.3, {'shot': {'ep': 8}, 'vol': -2}),
    ('vo', 0.0, 19.95),
    ('gap', 3.6, {'ov': [(0, 3.6, dict(kind='title', over='A video essay in two parts', title='Stay Tuned.', sub=TITLE_SUB,
                                         foot='Part One · The Reset'))], 'sfx': [(0.0, 'click-1.wav', -4)]}),
    ('vo', 19.95, 46.9),
    ('gap', 0.5, {}),
    ('vo', 46.9, 71.9),
    ('vo', 71.9, 80.5),
    ('sync', 'ref_lucy', 61.0, 68.0, {'vol': 0}),
    ('sync', 'wv_intros', 6.4, 15.0, {'shot': {'ep': 1}, 'ov': [(0.2, 8.2, dict(kind='era', year=1950, from_=1950, over='Episode 1 · 1950s',
        line='"Filmed before a live studio audience"', meta='4:3 · black & white · multi-camera · I Love Lucy, The Dick Van Dyke Show'))]}),
    ('vo', 80.5, 97.2),
    ('sync', 'wv_ep1_dinner', 41.7, 44.5, {'shot': {'ep': 1}}),
    ('vo', 99.1, 108.35),
    ('sync', 'wv_ep1_dinner', 64.0, 74.5, {'shot': {'ep': 1}, 'ov': [
        (0.6, 4.4, dict(kind='note', over='Sound', text='The laugh track withdraws.')),
        (5.4, 4.8, dict(kind='note', over='Editing', text='A sitcom shot, held long enough to turn into horror.'))]}),
    ('vo', 108.35, 113.55),
    ('sync', 'wv_intros', 62.0, 68.6, {'shot': {'ep': 2}, 'ov': [(0.2, 6.2, dict(kind='era', year=1960, over='Episode 2 · 1960s',
        line='The fantastic family sitcom', meta='Animated titles · canned laughter · Bewitched, I Dream of Jeannie'))]}),
    ('vo', 113.55, 147.1),
    ('gap', 1.5, {'ov': [(0, 1.5, dict(kind='bumper', style='standby', over='A word from our sponsors', text="We'll be right back."))],
                  'sfx': [(0.0, 'click-1.wav', -4)]}),
    ('vo', 147.1, 153.85),
    ('sync', 'wv_ad_toast', 56.4, 63.7, {'shot': {'ep': 1}, 'ov': [
        (0.4, 6.6, dict(kind='note', over='Commercial · Episode 1', text='Stark Industries made the shell that killed her parents.', accent='#FF453A'))]}),
    ('vo', 153.85, 160.6),
    ('sync', 'wv_intros', 104.2, 112.2, {'shot': {'ep': 3}, 'ov': [(0.2, 7.8, dict(kind='era', year=1970, over='Episode 3 · 1970s',
        line='Colour arrives', meta='Brady Bunch homage · single-camera look · laugh track', accent=ORANGE))]}),
    ('vo', 160.6, 177.95),
    ('sync', 'wv_ep3_geraldine', 48.3, 53.0, {'shot': {'ep': 3}}),
    ('vo', 178.3, 195.4),
    ('gap', 0.7, {}),
    ('gap', 5.0, {'ov': [(0, 5.0, dict(kind='title', over='Next week', title='The Rerun Ends.', sub='Part Two: from the 1980s to the streaming era.',
                                       foot='Stay tuned'))], 'sfx': [(0.0, 'click-1.wav', -6)]}),
]

SHOTS = [
    # cold open
    (0.0, 'wv_ep8_sitcom', 4.4, {'ep': 8}), (3.0, 'wv_ep8_sitcom', 8.8, {'ep': 8}), (5.7, 'wv_ep8_sitcom', 11.2, {'ep': 8}),
    (9.0, 'wv_ep8_sitcom', 26.0, {'ep': 8}), (11.35, None, 0, {}),
    (12.6, 'wv_ep8_hex', 0.5, {'ep': 8}), (14.8, 'wv_ep8_hex', 21.0, {'ep': 8, 'notag': 1}), (16.5, 'wv_ep8_hex', 40.0, {'ep': 8, 'notag': 1}),
    (17.45, 'wv_intros', 2.0, {'notag': 1}), (17.85, 'wv_intros', 66.0, {'notag': 1}), (18.25, 'wv_intros', 119.8, {'notag': 1}),
    (18.65, 'wv_intros', 170.0, {'notag': 1}), (19.05, 'wv_intros', 290.0, {'notag': 1}), (19.45, 'wv_intros', 313.0, {'notag': 1}),
    # thesis
    (19.95, 'ref_lucy', 132.0, {}), (23.85, 'ref_brady', 51.5, {}), (27.4, 'wv_ep1_dinner', 150.0, {'ep': 1}),
    (29.9, 'wv_ep1_dinner', 86.0, {'ep': 1, 'push': 0.06}),
    (43.75, 'wv_ep6_vision', 8.0, {'ep': 6}),
    # the room
    (46.9, 'gato_link', 173.8, {**GL43, 'ep': 1}),
    (55.35, 'ref_ads1950s', 472.0, {}), (58.3, 'ref_ads1950s', 394.0, {'fx': 'dim'}),
    (64.45, 'ref_lucy_open', 15.5, {}), (68.3, 'ref_dvd', 17.5, {}), (70.0, 'ref_addams', 1.0, {}),
    (71.9, 'ref_lucy', 40.0, {}), (76.5, 'ref_lucy', 100.0, {}),
    # ep1
    (80.5, 'ref_lucy', 120.0, {'slot': 'left', 'push': 0}), (93.4, 'wv_ep1_dinner', 30.0, {'ep': 1}), (90.5, 'wv_ep1_dinner', 22.0, {'ep': 1}),
    (99.1, 'wv_ep1_dinner', 77.0, {'ep': 1, 'push': 0.07}), (102.9, 'wv_ep1_dinner', 56.5, {'ep': 1}),
    (108.35, 'wv_ep1_dinner', 121.0, {'ep': 1}), (111.2, 'wv_ep1_dinner', 140.0, {'ep': 1}),
    # 1960s
    (113.55, 'ref_bewitched', 13.4, {}), (118.0, 'ref_bewitched', 20.5, {}), (118.7, 'ref_jeannie', 8.0, {}), (120.0, 'ref_jeannie', 15.5, {}),
    (121.6, 'ref_bewitched', 27.0, {}), (123.5, 'ref_ads1950s', 470.0, {'fx': 'dim', 'notag': 1}),
    (128.7, 'ref_laughbox', 13.0, {}), (130.7, 'ref_bewitched', 34.0, {}),
    (134.0, 'ref_bewitched', 6.7, {'slot': 'left', 'push': 0}),
    (136.7, 'wv_ep2_heli', 15.5, {'ep': 2, 'push': 0.08}),
    (139.6, 'wv_ep2_bee', 43.0, BEE), (142.5, 'wv_ep2_bee', 46.5, BEE),
    (145.4, 'rev_bee', 0.0, {**BEE, 'src': 'wvd/rev_bee.mp4', 'size': [1920, 1080], 'label': 'WandaVision', 'meta': 'Ep. 2 · Disney+ · 2021'}),
    # ads
    (147.1, 'gato_link', 436.3, {**GL43, 'label': 'Television commercials', 'meta': 'Archive · 1950s'}),
    (149.3, 'gato_link', 442.2, {**GL43, 'label': 'Television commercials', 'meta': 'Archive · 1950s'}),
    (151.2, 'wv_ad_toast', 22.5, {'ep': 1}), (153.85, 'wv_ad_watch', 1.5, {'ep': 2}),
    (157.45, 'wv_ad_watch', 19.0, {'ep': 2}),
    # 1970s
    (160.6, 'wv_ep1_open', 10.0, {'ep': 2}), (166.2, 'ref_brady', 51.0, {'slot': 'left', 'push': 0}),
    (169.6, 'ref_aitf', 6.5, {}), (173.7, 'wv_ep3_geraldine', 60.0, {'ep': 3}), (175.9, 'wv_ep3_geraldine', 40.0, {'ep': 3}),
    (178.3, 'wv_ep3_geraldine', 99.0, {'ep': 3, 'push': 0.07}),
    (180.2, 'wv_ep4_sword', 12.5, {'ep': 4}), (182.0, 'wv_ep4_sword', 19.5, {'ep': 4}),
    (185.6, 'wv_ep3_geraldine', 64.0, {'ep': 3, 'slot': 'crt', 'push': 0.02}),
    (190.0, 'wv_ep1_dinner', 140.0, {'ep': 1, 'notag': 1}), (190.8, 'rev_bee', 2.0, {**BEE, 'src': 'wvd/rev_bee.mp4', 'size': [1920, 1080], 'notag': 1}),
    (191.6, 'wv_ep4_sword', 14.0, {'ep': 4, 'notag': 1}), (192.8, 'wv_ep6_vision', 12.0, {'ep': 6}),
]
# diptych partners (right panels) share the VO span of the left panel
SHOTS += [(80.5001, 'wv_ep1_dinner', 11.0, {'ep': 1, 'slot': 'right', 'push': 0})]
SHOTS += [(134.0001, 'wv_intros', 66.0, {'slot': 'right', 'push': 0, 'label': 'WandaVision', 'meta': 'Ep. 2 · Disney+ · 2021'})]
SHOTS += [(166.2001, 'wv_intros', 119.3, {'slot': 'right', 'push': 0, 'label': 'WandaVision', 'meta': 'Ep. 3 · Disney+ · 2021'})]

GUIDE = [dict(ep=1, era='1950s', refs='I Love Lucy · The Dick Van Dyke Show'), dict(ep=2, era='1960s', refs='Bewitched · I Dream of Jeannie'),
         dict(ep=3, era='1970s', refs='The Brady Bunch · The Partridge Family', accent=ORANGE),
         dict(ep=4, era='Now', refs='Outside Westview: the Marvel Cinematic Universe', accent='#FF453A'),
         dict(ep=5, era='1980s', refs='Family Ties · Growing Pains · Full House'), dict(ep=6, era='2000s', refs='Malcolm in the Middle'),
         dict(ep=7, era='2010s', refs='Modern Family · The Office'), dict(ep=8, era='Now', refs='Prestige drama: memory, "Previously on"', accent='#FF453A'),
         dict(ep=9, era='Now', refs='The Marvel finale', accent='#FF453A')]

OVS = [
    (32.7, 34.3, dict(kind='kicker', text='A cure.', size=120)),
    (34.35, 43.7, dict(kind='guide', over='Tonight on WandaVision', title='Seventy years of television, one decade an episode.', rows=GUIDE, step=0.85)),
    (48.1, 55.3, dict(kind='stat', over='American homes with a television', source='Source: Nielsen / Television Bureau of Advertising',
                      items=[dict(n=9, suf='%', label='in 1950', at=0.2), dict(n=87, suf='%', label='by 1960', at=4.3)])),
    (58.3, 64.35, dict(kind='quote', quote='Television was sold to postwar families as a new domestic hearth, a machine to hold the home together.',
                       who='Lynn Spigel (paraphrased)', work='Make Room for TV · University of Chicago Press · 1992', size=50)),
    (64.6, 68.2, dict(kind='note', over='Industry · single sponsorship', text='The sponsor owned the opening. The show came second.')),
    (73.0, 76.4, dict(kind='note', over='Production', text='Three cameras, shot on film before a live audience. Desilu, 1951.')),
    (80.6, 85.5, dict(kind='head', over='Form', text='Black & white. 4:3. Proscenium blocking.')),
    (85.6, 90.4, dict(kind='head', over='Form', text='Flat high-key light. A real studio audience.')),
    (111.4, 113.5, dict(kind='counter', n=1)),
    (116.0, 118.0, dict(kind='note', over='Lynn Spigel · Welcome to the Dreamhouse · 2001', text='"The fantastic family sitcom"')),
    (123.5, 128.6, dict(kind='quote', quote='The problem that has no name.', who='Betty Friedan', work='The Feminine Mystique · 1963', size=66)),
    (128.8, 130.6, dict(kind='note', over='Sound', text='Canned laughter, played from a machine.')),
    (134.05, 136.6, dict(kind='head', over='Title sequences', text='Animated titles, 1964 → 2021.')),
    (137.5, 138.3, dict(kind='flash', strength=0.28)),
    (137.6, 139.6, dict(kind='note', over='Mise-en-scène', text='The first colour in Westview is red.', accent='#FF453A')),
    (145.4, 147.1, dict(kind='bumper', style='rewind')),
    (145.6, 147.1, dict(kind='counter', n=2)),
    (154.0, 157.4, dict(kind='note', over='Commercial · Episode 2', text='Strucker: the HYDRA scientist who experimented on the twins.', accent='#FF453A')),
    (162.0, 166.1, dict(kind='note', over='Technology', text='Most American homes watched in colour by the early 1970s.')),
    (166.25, 169.5, dict(kind='head', over='Title sequences', text='The grid, 1969 → 2021.', accent=ORANGE)),
    (170.0, 173.6, dict(kind='note', over='Norman Lear · CBS · 1971', text='The "relevance" sitcom lets the news into the living room.')),
    (180.3, 181.0, dict(kind='flash', strength=0.4)),
    (180.6, 182.0, dict(kind='counter', n=3)),
    (182.4, 185.5, dict(kind='note', over='Aspect ratio', text='Outside the sitcom, the frame goes wide: 2.39:1.')),
    (190.0, 192.7, dict(kind='counter', n=3, text='03 · holding')),
    (194.6, 195.4, dict(kind='black')),
]

SFX = [(11.35, 'cinematic-deep-boom.wav', 2), (145.45, 'cc0-whoosh-reverse.wav', -2), (137.55, 'ding-1.wav', -10),
       (180.25, 'tech-glitch-1.wav', -3), (17.45, 'tick-1.wav', -12), (192.85, 'cinematic-heartbeat.wav', -4)]

BEDS = [(0, 0, None, 0)]  # placeholder; real beds set below after timing is known

if __name__ == '__main__':
    tl, v2T = build(plan, SHOTS, OVS, SFX, 'vo_p1.wav', 'p1.json', beds=[])
    # beds: Piano Reflections from the thesis to the ad break, Silent Descent from Geraldine to the end
    beds = [(v2T(19.95), v2T(147.1), 'mixkit-22.mp3', 4.0), (v2T(160.6), tl['dur'] - 5.6, 'mixkit-614.mp3', 0.0)]
    build(plan, SHOTS, OVS, list(SFX), 'vo_p1.wav', 'p1.json', beds=beds)
