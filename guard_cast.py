"""Who is who. Avatars and clips are Microsoft Rocketbox names (MIT licence)."""
M = [("idle", "m_idle_neutral_01", 0), ("look", "m_idle_look_around_01", 0), ("walk", "m_walk_neutral", 0)]
F = [("idle", "f_idle_neutral_01", 0), ("look", "f_idle_look_around_01", 0), ("walk", "f_walk_neutral", 0)]
CAST = {
    "guard": dict(avatar="Security_Male_01", sex="m", clips=M + [("phone", "m_cell_phone_textmessage", 0)]),
    "guard2": dict(avatar="Security_Female_01", sex="f", clips=F + [("phone", "f_cell_phone_textmessage", 0)]),
    "attendant": dict(avatar="Construction_Male_03", sex="m", clips=M),
    "man": dict(avatar="Male_Adult_12", sex="m", clips=M),
    "woman": dict(avatar="Female_Adult_11", sex="f", clips=F),
}
