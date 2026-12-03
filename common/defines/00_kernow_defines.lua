-- Kernow: the game's own start and end dates.
--
-- Without this file the base game's NGame.START_DATE (1936.1.1) stays in force,
-- and the game builds its starting world in 1936 - by which time Pym (1643),
-- Charles I (1649), Montrose (1650) and Argyll (1661) have all expired as
-- country leaders, so four of the seven countries start with no leader for
-- their ruling party.  The start date is the earliest bookmark (the Long
-- Parliament, 1 November 1640).

NDefines.NGame.START_DATE = "1640.11.1.12"
NDefines.NGame.END_DATE = "1700.1.1.1"
