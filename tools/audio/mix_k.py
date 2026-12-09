# Sound mix of the potato film on the trimmed voice timeline. Run from the project root: python tools/audio/mix_k.py
import os, sys, json, random
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mixlib import Mix
S = os.path.join(R, "_work", "snd")
P = lambda n: os.path.join(S, n + ".mp3")
END = json.load(open(os.path.join(R, "plan.json")))["end"]
m = Mix(END); random.seed(5)
A = lambda n, at, lv, **kw: m.add(P(n), at, target=lv, **kw)
A("m_secret_garden", 0.0, -33, dur=END, loop=True, bus="music", fin=0.02, fout=0.3)
# k01 hook: countryside breeze, the soldiers' heels snap together on "в другую сторону"
A("x_breeze", 0.0, -40, dur=4.5, fout=0.4); A("x_march", 3.45, -35, start=2.0, dur=0.55, fout=0.2)
# k02 court laughter
A("x_men_laugh", 5.0, -29, dur=2.3, fout=0.5); A("x_big_laugh", 7.15, -30, dur=1.5, fout=0.5)
# k03 famine: cold wind, moaning, empty bowl, the years tear off
A("x_wind", 8.5, -38, dur=3.7, fout=0.5); A("x_moan", 8.6, -44, dur=3.5, fout=0.5); A("x_bowl", 9.55, -38)
for t in (10.86, 11.40, 11.62): A("x_paper_crinkle", t, -40, dur=0.22, fout=0.08)
# k04 hills grow, k05 family by the hearth
A("x_birds_morning", 12.1, -41, dur=1.9, fout=0.4); A("x_breeze", 12.1, -41, dur=1.9, fout=0.3)
A("x_fire", 13.9, -38, dur=1.9, fout=0.3); A("x_eat", 14.15, -34); A("x_bowl", 15.0, -40)
# k06 square: hens, grumbling crowd on "ненавидели"
A("x_hens", 15.7, -42, dur=3.3, fout=0.4); A("x_angry_crowd", 17.3, -37, dur=1.7, fout=0.4)
# k07 bite, chew, the potato drops, the dog sniffs and whimpers away
A("x_chew_crunch", 19.62, -30); A("x_eat", 19.9, -34); A("x_bag_drop", 21.83, -40, fin=0.004)
A("x_dog_sniff", 21.95, -32, dur=0.95, fout=0.2); A("x_dog_whimper", 22.42, -34, dur=0.75, fout=0.25); A("x_breeze", 18.95, -42, dur=4.0, fout=0.3)
# k08 carts on the roads
A("x_horse_walk", 22.95, -34, dur=2.35, fout=0.3); A("x_neigh", 23.4, -40); A("x_farm_amb", 22.95, -42, dur=2.3, fout=0.3)
# k09 sacks into the ditch
for t, lv in ((25.9, -36), (26.3, -36), (26.85, -36)): A("x_grass_step", t - 0.1, lv - 2)
A("x_splash", 26.37, -32); A("x_splash", 26.77, -33); A("x_splash_big", 27.3, -31, dur=0.9, fout=0.3)
# k10 decree: drum roll, the scroll, murmuring refusal
A("x_drum_roll", 27.3, -36, dur=1.0, fout=0.3); A("x_paper_crinkle", 27.35, -37, dur=0.7, fout=0.2); A("x_angry_crowd", 28.95, -40, dur=1.4, fout=0.4)
# k11 study: papers, candle
A("x_papers", 30.45, -36, dur=0.9, fout=0.3); A("x_fire", 30.4, -44, dur=3.0, fout=0.4)
# k12 day -> night: breeze, crickets come in, guards march off
A("x_breeze", 33.45, -40, dur=2.7, fout=0.4); A("x_crickets", 36.0, -37, dur=1.7, fin=0.3, fout=0.2); A("x_march", 36.9, -35, dur=0.9, fout=0.4)
# k13 peek
A("x_farm_amb", 37.6, -42, dur=2.3, fout=0.3); A("x_leaves", 37.7, -42, dur=1.0, fout=0.3)
# k14 vault: coins
A("x_coins", 40.05, -36); A("x_coins2", 41.0, -38); A("x_coins", 42.3, -35)
# k15 keyhole feast
A("x_door_creak", 42.85, -38, dur=0.9, fout=0.3); A("x_eat_crispy", 43.45, -34, dur=1.9, fout=0.4); A("x_men_laugh", 44.95, -32, dur=0.8, fout=0.3)
# k16..k20 night: crickets bed, owl, fence creak, twig, steps, digging, latch
A("x_crickets", 45.7, -36, dur=11.6, fin=0.05, fout=0.4); A("x_owl", 45.9, -46, start=3.0, dur=2.0, fout=0.5)
A("x_creak", 46.85, -32); A("x_twig", 47.5, -36)
A("x_grass_walk", 47.95, -36, dur=2.1, fout=0.3); A("x_hay_steps", 48.6, -42, dur=1.4, fout=0.3)
A("x_dig1", 50.32, -30); A("x_shovel_stab", 50.62, -33); A("x_dig2", 50.95, -32); A("x_dig3", 51.25, -34); A("x_grass_walk", 51.2, -38, dur=0.8, fout=0.3)
A("x_dig2", 52.45, -35); A("x_dig3", 52.9, -37); A("x_latch", 53.8, -38)
A("x_grass_walk", 54.85, -38, dur=2.3, fout=0.3)
# k21 years later: rooster, birds, kids, food
A("x_rooster", 57.3, -32, dur=1.8, fout=0.5); A("x_birds_morning", 57.3, -41, dur=4.5, fout=0.5); A("x_hens", 58.2, -43, dur=3.6, fout=0.4)
A("x_kids_play", 58.6, -38, dur=2.2, fout=0.5); A("x_eat", 59.2, -38); A("x_kid_laugh", 60.9, -36)
# k22 smug villagers, k23 terrace, k24 grave, k25 the country
A("x_men_laugh", 62.35, -33, dur=1.2, fout=0.4); A("x_breeze", 61.85, -42, dur=3.5, fout=0.4)
A("x_birds_morning", 65.3, -42, dur=2.9, fout=0.4); A("x_papers", 66.3, -39, dur=0.6, fout=0.2)
A("x_wind", 68.15, -40, dur=1.8, fout=0.4)
# k26 final: tiptoe steps behind the soldiers
for i, t in enumerate([70.1, 70.45, 70.8, 71.15, 71.5]): A("x_grass_step", t, -39 - (i % 2))
A("x_breeze", 69.9, -42, dur=3.25, fout=0.3)
vo = os.path.join(R, "public", "audio", "vo.wav")
print(m.render(vo, os.path.join(R, "public", "audio", "mix.wav"), vo_target=-16.0, duck_db=8.0, end_fade=0.12))
