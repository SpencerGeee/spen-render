"""The people on the estate: Microsoft Rocketbox avatars and clips (MIT licence), made with the script beside this one.
python estate_people.py NAME -> out/NAME.glb"""
import sys, types
from pathlib import Path
M = [("walk", "m_walk_neutral", 32), ("idle", "m_idle_neutral_01", 240)]
F = [("walk", "f_walk_neutral", 32), ("idle", "f_idle_neutral_01", 240)]
cast = types.ModuleType("guard_cast"); cast.CAST = {
    "worker": dict(avatar="Construction_Male_03", clips=M + [("work", "m_work_mid", 300), ("low", "m_crouch_gestic", 260)]),
    "agent": dict(avatar="Male_Adult_12", clips=M + [("talk", "m_gestic_talk_neutral_01", 260), ("photo", "m_take_picture", 260)]),
    "woman": dict(avatar="Female_Adult_11", clips=F + [("look", "f_idle_look_around_01", 200)], skin=("body", "head"))}
sys.modules["guard_cast"] = cast; f = Path(__file__).with_name("guard_people.py"); exec(compile(f.read_text(encoding="utf8"), str(f), "exec"), dict(__name__="__main__", __file__=str(f)))
