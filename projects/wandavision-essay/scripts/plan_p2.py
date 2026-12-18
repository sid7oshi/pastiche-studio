"""STAY TUNED, Part 2: THE RERUN ENDS. VO = Gato's clone, one take (Knock On/vo/wv/takes/gato_p2.mp3 → audio/vo_p2.wav).
VO times are seconds in that file (word map: Knock On/vo/wv/gato_p2_words.json)."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from build import build

RED, BLUE = '#FF453A', '#0A84FF'
BEE = {'crop': [160, 0, 1360, 1020], 'ep': 2}
PIE = {'crop': [380, 0, 1160, 870], 'ep': 5}        # burned subtitles sit below y=870
GL43 = {'crop': [240, 0, 1440, 1080]}
REV = {**BEE, 'src': 'wvd/rev_bee.mp4', 'size': [1920, 1080]}

CITED = [
    'Boym, Svetlana. <i>The Future of Nostalgia</i>. Basic Books, 2001.',
    'Friedan, Betty. <i>The Feminine Mystique</i>. W. W. Norton, 1963.',
    'Hutcheon, Linda. <i>A Theory of Parody: The Teachings of Twentieth-Century Art Forms</i>. Methuen, 1985.',
    'Lotz, Amanda D. <i>The Television Will Be Revolutionized</i>. New York University Press, 2007.',
    'Mills, Brett. "Comedy Vérité: Contemporary Sitcom Form." <i>Screen</i> 45, no. 1 (2004): 63–78.',
    'Mittell, Jason. <i>Complex TV: The Poetics of Contemporary Television Storytelling</i>. NYU Press, 2015.',
    'Spigel, Lynn. <i>Make Room for TV</i>. University of Chicago Press, 1992. <i>Welcome to the Dreamhouse</i>. Duke University Press, 2001.',
    '<i>WandaVision</i>. Created by Jac Schaeffer, directed by Matt Shakman. Marvel Studios / Disney+, 2021.',
]
CLIPS = ('Clips, used for criticism and education: I Love Lucy (CBS, 1951) · The Dick Van Dyke Show (CBS, 1961) · Bewitched (ABC, 1964) · '
         'I Dream of Jeannie (NBC, 1965) · The Addams Family (ABC, 1964) · The Brady Bunch (ABC, 1969) · All in the Family (CBS, 1971) · '
         'Family Ties (NBC, 1982) · Growing Pains (ABC, 1985) · Full House (ABC, 1987) · Malcolm in the Middle (Fox, 2000) · The Office (NBC, 2005) · '
         'Modern Family (ABC, 2009) · WandaVision (Disney+, 2021). Music: "Piano Reflections", "Silent Descent" (Mixkit Free Licence). '
         'Narration: voice clone of the author (ElevenLabs).')

plan = [
    ('gap', 0.9, {'ov': [(0, 0.9, dict(kind='bumper', style='static'))], 'sfx': [(0.0, 'tech-glitch-2.wav', -8)]}),
    ('vo', 0.0, 6.0),
    ('gap', 3.6, {'ov': [(0, 3.6, dict(kind='title', over='Stay Tuned · Part Two', title='The Rerun Ends.', sub='WandaVision and the history of American television',
                                         foot='1980s → now'))], 'sfx': [(0.0, 'click-1.wav', -6)]}),
    ('sync', 'wv_intros', 179.3, 186.4, {'shot': {'ep': 5}, 'ov': [(0.2, 6.9, dict(kind='era', year=1980, over='Episode 5 · 1980s',
        line='"You wander the world with a vision of what life could be"', meta='4:3 · laugh track · Family Ties, Growing Pains, Full House', accent=BLUE))]}),
    ('vo', 6.2, 36.85),
    ('vo', 36.85, 51.6),
    ('vo', 51.6, 54.72),
    ('sync', 'wv_ep5_fight', 93.8, 103.7, {'shot': {'ep': 5}, 'ov': [
        (0.4, 9.2, dict(kind='note', over='Episode endings', text='The end credits roll. The fight does not stop.'))]}),
    ('vo', 54.72, 59.9),
    ('sync', 'wv_ep5_pietro', 46.9, 49.4, {'shot': PIE}),
    ('vo', 60.2, 67.95),
    ('sync', 'wv_ep6_open', 3.9, 11.7, {'shot': {'ep': 6}, 'ov': [(0.2, 7.4, dict(kind='era', year=2000, over='Episode 6 · 2000s',
        line='"Don\'t try to fight the chaos, don\'t question what you\'ve done"', meta='16:9 · single camera · no laugh track · Malcolm in the Middle'))]}),
    ('vo', 68.1, 89.2),
    ('vo', 89.5, 106.75),
    ('sync', 'wv_ep7_conf2', 1.1, 9.7, {'shot': {'ep': 7}, 'ov': [
        (0.3, 8.2, dict(kind='note', over='Episode 7 · the talking head', text='The confessional admits what the sitcom hides.'))]}),
    ('vo', 106.75, 109.75),
    ('sync', 'wv_ep7_agatha', 7.7, 13.7, {'shot': {'ep': 7}}),
    ('vo', 109.75, 111.6),
    ('gap', 0.4, {}),
    ('vo', 111.6, 133.0),
    ('vo', 133.0, 140.9),
    ('sync', 'wv_ep8_grief', 131.4, 137.7, {'shot': {'ep': 8}}),
    ('vo', 140.92, 158.25),
    ('sync', 'wv_ep9_goodbye', 112.3, 124.6, {'shot': {'ep': 9, 'fx': 'lift'}}),
    ('vo', 158.25, 190.55),
    ('gap', 0.5, {}),
    ('vo', 190.65, 197.9),
    ('gap', 2.2, {'shot': {'tag': 'wv_ep8_sitcom', 'in': 27.0, 'ep': 8, 'notag': 1, 'push': 0.05}}),
    ('gap', 1.4, {'ov': [(0, 1.4, dict(kind='tvoff'))], 'sfx': [(0.0, 'click-1.wav', -4)]}),
    ('gap', 1.0, {}),
    ('gap', 12.0, {'ov': [(0, 12.0, dict(kind='cite', lines=CITED, size=21, foot=CLIPS))]}),
    ('gap', 4.0, {'ov': [(0, 4.0, dict(kind='title', bg=True, over='A video essay', title='Stay Tuned.',
        sub='Introduction to Screen Studies · FLAME University · 2026', foot='Written, narrated and edited by Siddharth Doshi'))]}),
]

SHOTS = [
    # previously on
    (0.0, 'wv_ep1_dinner', 140.0, {'ep': 1, 'notag': 1}), (1.2, 'rev_bee', 0.5, {**REV, 'notag': 1}),
    (2.0, 'wv_ep4_sword', 12.8, {'ep': 4, 'notag': 1}), (2.9, 'wv_intros', 119.5, {'notag': 1}), (3.9, 'wv_ep8_sitcom', 26.0, {'ep': 8, 'notag': 1}),
    # 1980s context
    (6.2, 'ref_growingpains', 53.0, {}), (9.8, 'ref_fullhouse', 12.8, {}), (11.6, 'ref_growingpains', 7.6, {}),
    (14.6, 'ref_familyties', 30.0, {'fx': 'dim', 'notag': 1}),
    (17.8, 'ref_growingpains', 46.0, {}), (21.2, 'ref_familyties', 7.5, {}), (24.0, 'ref_familyties', 52.0, {}),
    (27.1, 'ref_fullhouse', 64.0, {}), (30.3, 'ref_fullhouse', 77.0, {}), (33.9, 'ref_fullhouse', 80.0, {'fx': 'dim', 'notag': 1}),
    # ep5
    (36.85, 'ref_familyties', 0.2, {'slot': 'left', 'push': 0}),
    (41.4, 'gato_link', 572.0, {**GL43, 'ep': 5}), (43.5, 'wv_intros', 234.0, {'ep': 5}),
    (46.5, 'wv_ep5_fight', 63.5, {'ep': 5}), (51.6, 'wv_ep5_fight', 72.0, {'ep': 5}),
    (54.72, 'wv_ep5_pietro', 20.0, PIE), (57.2, 'wv_ep5_pietro', 41.0, PIE),
    (60.2, 'ref_bewitched', 27.0, {}), (66.1, 'wv_ep5_pietro', 56.2, {**PIE, 'push': 0.07}),
    # 2000s
    (68.1, 'ref_malcolm', 20.5, {}), (71.4, 'ref_malcolm', 4.0, {}), (74.7, 'ref_malcolm', 12.4, {}), (77.4, 'ref_malcolm', 16.4, {}),
    (79.6, 'ref_malcolm', 24.8, {'slot': 'left', 'push': 0}),
    (83.1, 'wv_ep6_vision', 1.0, {'ep': 6}), (85.6, 'wv_ep6_vision', 12.0, {'ep': 6, 'push': 0.06}),
    # 2010s
    (89.5, 'ref_office', 230.0, {}), (91.1, 'ref_office', 461.0, {}), (92.2, 'ref_modern', 358.0, {}), (94.7, 'ref_modern', 215.0, {}),
    (98.2, 'ref_office', 307.0, {}), (100.5, 'wv_ep7_conf2', 51.5, {'ep': 7}), (103.5, 'wv_ep7_conf2', 61.5, {'ep': 7, 'push': 0.06}),
    (106.75, 'wv_ep7_agatha', 33.0, {'ep': 7}), (109.75, 'wv_ep7_agatha', 49.5, {'ep': 7, 'push': 0.06}),
    # streaming / prestige
    (111.6, 'wv_ep8_hex', 2.0, {'ep': 8}), (115.6, 'wv_ep8_hex', 76.0, {'ep': 8, 'fx': 'dim', 'notag': 1}),
    (123.4, 'wv_intros', 297.0, {'ep': 6, 'notag': 1}), (129.4, 'wv_ep8_grief', 25.0, {'ep': 8}),
    (133.0, 'wv_ep8_sitcom', 4.4, {'ep': 8}), (135.7, 'wv_ep8_sitcom', 13.0, {'ep': 8}), (136.85, None, 0, {}),
    (137.45, 'wv_ep8_grief', 100.0, {'ep': 8}),
    # finale
    (140.92, 'wv_ep9_fight', 2.0, {'ep': 9}), (143.4, 'wv_ep9_fight', 117.0, {'ep': 9}), (145.5, 'wv_ep9_fight', 156.0, {'ep': 9}),
    (146.8, 'wv_ep9_fight', 233.0, {'ep': 9}), (149.1, 'wv_ep9_fight', 272.0, {'ep': 9}), (150.5, 'wv_ep9_goodbye', 50.0, {'ep': 9, 'fx': 'lift'}),
    (153.0, 'wv_ep9_goodbye', 75.0, {'ep': 9, 'push': 0.05, 'fx': 'lift'}),
    # verdict
    (158.25, 'wv_ep1_dinner', 22.0, {'ep': 1, 'fx': 'dim', 'notag': 1}),
    (170.0, 'ref_lucy', 120.0, {'slot': 'left', 'push': 0}),
    (174.5, 'wv_ep8_sitcom', 4.4, {'ep': 8}), (177.8, 'wv_ep8_sitcom', 8.8, {'ep': 8, 'fx': 'dim', 'notag': 1}),
    (186.3, 'wv_ep8_hex', 40.0, {'ep': 8}), (188.5, 'wv_intros', 2.0, {'ep': 1, 'push': 0.06}),
    (190.65, 'ref_fullhouse', 77.0, {}), (193.6, 'wv_ep8_sitcom', 25.0, {'ep': 8, 'push': 0.08}),
]
SHOTS += [(36.8501, 'wv_intros', 169.0, {'slot': 'right', 'push': 0, 'label': 'WandaVision', 'meta': 'Ep. 5 · Disney+ · 2021'})]
SHOTS += [(79.6001, 'wv_ep6_open', 0.5, {'slot': 'right', 'push': 0, 'ep': 6})]
SHOTS += [(170.0001, 'wv_ep1_dinner', 11.0, {'slot': 'right', 'push': 0, 'ep': 1})]

OVS = [
    (4.6, 6.0, dict(kind='counter', n=3, text='03 · holding')),
    (14.6, 17.7, dict(kind='kicker', text='The multi-channel transition', size=78, sub='Amanda D. Lotz · The Television Will Be Revolutionized · 2007')),
    (9.9, 13.9, dict(kind='note', over='Technology · industry', text='Cable, the remote, the VCR: the network audience splinters.')),
    (24.1, 26.9, dict(kind='note', over='Family Ties · NBC · 1982', text='Ex-hippie parents, a Reagan-loving son.')),
    (27.2, 33.8, dict(kind='note', over='Full House · ABC · 1987', text='A widowed father. The hug. The swelling music.')),
    (33.9, 36.75, dict(kind='kicker', text='22 minutes.', size=120, sub='Grief, managed')),
    (36.9, 41.3, dict(kind='head', over='Title sequences', text='Hand-drawn titles, 1982 → 2021.', accent=BLUE)),
    (43.6, 46.4, dict(kind='note', over='Episode 5 title', text='"On a Very Special Episode…"')),
    (52.2, 54.6, dict(kind='counter', n=4, text='04 · failing', fail=True)),
    (60.3, 65.8, dict(kind='note', over='Bewitched · recasting', text='Darrin: Dick York (1964–69), then Dick Sargent (1969–72).')),
    (79.65, 82.9, dict(kind='head', over='Form · aspect ratio', text='Single camera. Direct address. 4:3 → 16:9.')),
    (87.4, 88.2, dict(kind='flash', strength=0.4)),
    (87.6, 89.2, dict(kind='counter', n=5, text='05 · failing', fail=True)),
    (90.0, 93.9, dict(kind='note', over='The mockumentary', text='The glance at the camera becomes the joke.')),
    (98.2, 100.4, dict(kind='note', over='Brett Mills · Screen · 2004', text='"Comedy vérité"')),
    (115.6, 122.9, dict(kind='kicker', text='Complex TV', size=110, sub='Jason Mittell · 2015 · serial memory, season-long arcs')),
    (123.5, 128.8, dict(kind='note', over='Distribution · Disney+', text='Released weekly, 15 January to 5 March 2021.')),
    (129.5, 132.8, dict(kind='era', year=2020, over='Episode 8 · now', line='"Previously On"', meta='Prestige drama · flashback · serial memory', accent=RED)),
    (136.85, 137.45, dict(kind='black')),
    (150.6, 152.3, dict(kind='counter', label='Reset', text='none', fail=True)),
    (158.5, 161.9, dict(kind='kicker', text='Homage. Parody. Critique.', size=84, solid=True)),
    (162.1, 167.4, dict(kind='quote', quote='Repetition with critical distance.', who='Linda Hutcheon', work='A Theory of Parody · 1985', size=66, solid=True)),
    (167.5, 169.9, dict(kind='kicker', text='Grief.', size=150, accent=RED, solid=True)),
    (170.05, 174.4, dict(kind='head', over='Homage', text='Every lens, every laugh.')),
    (177.8, 186.2, dict(kind='quote', quote='Reflective nostalgia thrives in algia, the longing itself.', who='Svetlana Boym',
                        work='The Future of Nostalgia · 2001 · restorative vs reflective', size=54)),
    (186.4, 188.4, dict(kind='note', over='Wanda', text='Restorative: rebuild the lost home.')),
    (188.6, 190.4, dict(kind='note', over='WandaVision', text='Reflective: show the cracks.')),
]

SFX = [(136.9, 'cinematic-deep-boom.wav', 0), (87.45, 'tech-glitch-1.wav', -4), (52.25, 'tick-1.wav', -10), (167.5, 'cinematic-cine-hit.wav', -6)]

if __name__ == '__main__':
    tl, v2T = build(plan, SHOTS, OVS, SFX, 'vo_p2.wav', 'p2.json', beds=[])
    beds = [(v2T(6.2), v2T(111.6), 'mixkit-22.mp3', 20.0), (v2T(111.6), v2T(197.9) + 3.4, 'mixkit-614.mp3', 0.0)]
    build(plan, SHOTS, OVS, SFX, 'vo_p2.wav', 'p2.json', beds=beds)
