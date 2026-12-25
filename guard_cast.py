"""Who is who. Avatars and clips are Microsoft Rocketbox names (MIT licence). head: take the head from another avatar. drop: parts left out."""
M = [("idle", "m_idle_neutral_01", 350), ("look", "m_idle_look_around_01", 139), ("walk", "m_walk_neutral", 32)]
F = [("idle", "f_idle_neutral_01", 350), ("look", "f_idle_look_around_01", 200), ("walk", "f_walk_neutral", 32)]
P = [("phone", "m_cell_phone_textmessage", 420)]
CAST = {
    "guard": dict(avatar="Security_Male_01", head="Construction_Male_03", clips=M + P, skin=("body",), cap=1.6, fine=1.5, round=True),
    "reliever": dict(avatar="Security_Male_01", head="Male_Adult_12", clips=M, skin=("body",), cap=1.6, round=True),
    "attendant": dict(avatar="Construction_Male_03", head="Male_Adult_12", drop=("helmet", "tools"), clips=M),
    "man": dict(avatar="Male_Adult_12", clips=M),
    "woman": dict(avatar="Female_Adult_11", clips=F, skin=("body", "head")),
    # Seen from a few metres or more: small pictures, fewer points.
    "walker_m": dict(avatar="Male_Adult_12", clips=M[2:] + [("idle", "m_idle_neutral_01", 90)], fine=.5, thin=.45),
    "walker_f": dict(avatar="Female_Adult_11", clips=F[2:], skin=("body", "head"), fine=.5, thin=.45),
    "worker": dict(avatar="Construction_Male_03", clips=M[2:] + [("idle", "m_idle_neutral_01", 90)], fine=.5, thin=.45),
}
