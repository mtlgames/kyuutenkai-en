# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/setup.md`: `setup_repo.py --rom` lists one file in `rom.sha1`; a disc with CD audio (24 .bin tracks here) needs the other tracks appended with `sha1sum`.
- `references/setup.md`: the PCSX-Redux GUI keyboard check needs real window focus, so an unattended run can't do it; `emu.py --selfcheck` proves headless input only.
