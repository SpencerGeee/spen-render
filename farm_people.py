"""The farm's people: Microsoft Rocketbox avatars and clips (MIT licence), made with guard_people.py and kept uncompressed for Blender.
python farm_people.py NAME -> out/NAME-raw.glb"""
import sys, types
from pathlib import Path
cast = types.ModuleType("guard_cast"); cast.CAST = {
    "guard": dict(avatar="Security_Male_01", head="Construction_Male_03", clips=[("idle", "m_idle_neutral_01", 200), ("phone", "m_cell_phone_textmessage", 300)], skin=("body",), cap=1.6, round=True),
    "attendant": dict(avatar="Construction_Male_03", head="Male_Adult_12", drop=("helmet", "tools"), clips=[("phone", "m_cell_phone_textmessage", 300), ("walk", "m_walk_neutral", 32)]),
    "keeper": dict(avatar="Female_Adult_11", clips=[("note", "f_documents_check", 300), ("walk", "f_walk_neutral", 32), ("idle", "f_idle_neutral_01", 200)], skin=("body", "head")),
    "buyer": dict(avatar="Male_Adult_12", clips=[("talk", "m_gestic_talk_neutral_01", 260), ("idle", "m_idle_neutral_01", 200)])}
sys.modules["guard_cast"] = cast; f = Path(__file__).with_name("guard_people.py"); exec(compile(f.read_text(encoding="utf8").replace("; raw.unlink()", ""), str(f), "exec"), dict(__name__="__main__", __file__=str(f)))
