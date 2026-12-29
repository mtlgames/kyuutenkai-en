# Visual-QA reviewer brief - Kyuutenkai (PS1 pinball, 1995)

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only: no edits to the
repo, no git, no subagents. Each image pairs the English build (left) with the original disc at the same moment (right)
where both exist. A sheet holds one or two frames of one screen.

## Judge
All text in this game is drawn into the graphics: labels, buttons, wooden boards, name plates and title cards.
An `issue` is any of:
- Japanese still visible on the English side, except as listed below;
- text overflowing its board, button or panel, clipped by a frame, or running off screen;
- text off-centre where the original centres it: a label on its button, a title on its card, a prompt on the screen;
- garbage tiles, wrong or missing glyphs, a letter cut at its edge, stray pixels across or beside letters;
- a leftover Japanese stroke beside or under the English;
- broken line breaks: a word split mid-line, or a sentence whose last line is one word. A title, label or name plate of
  two or three words may be stacked on two lines ("Starting / School", "FOUR HEAVENLY / KINGS");
- an empty board, button or panel where the original has text;
- a cursor or icon covering a letter in a way the original's cursor doesn't cover its text;
- English that is misspelled, ungrammatical, or doesn't say what the original says;
- a name or term that differs from the glossary.

A defect that repeats across sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor" or "nit" is
never a reason for `ok`.

Standing non-bugs, `ok`:
- anything identical on the original's side, including English the original already had (CHARACTER SELECT, GAME OVER,
  BONUS POINT, PAUSE, colour bar labels). The FOUR HEAVENLY KINGS plate is our redraw of 四天王: judge it;
- the big logo 球転界 on the title screen and in the opening, kept by the owner's ruling;
- the two sides showing a different ball position, animation phase, score, blink or fade: they are separate runs;
- boss card titles whose letters each have another colour, and change colour between frames: the original cycles its
  palette too;
- a menu row drawn dim, because it can't be chosen, or highlighted, because it is;
- the `W`, `M`, `.` and `!` initials, 999999990 scores and 99:59 times: test saves made to be as wide as possible;
- a scene still fading in, or a boss stage with no text;
- lines cut by the edge of a `crt_` tile. These sheets show the top or bottom half of a 640x480 screen, the English
  build above and the original below. The halves overlap, so each line is whole on one of them.
- Sheets whose id has `unavailable`, `stamps`, `memcard_none`, `loadfail` or `savefail` force a message on screen, so
  the scene around it may not fit it (a date letter where the frequency digits go). Judge the message's own lettering.
