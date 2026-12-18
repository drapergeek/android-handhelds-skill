# Printable Cheat Sheet

`kit/cheatsheet.html` is a two-page US Letter sheet in a retro-arcade style. The front is the controls for playing; the back ("Tinker Zone") covers Android gestures, menus to explore, and what's safe to change versus what to ask about first. Print it double-sided, flipping on the long edge.

## Tailor it to the intake answers
- Header: device name. Footer: "<FAMILY> ARCADE" or whatever they like.
- Delete cards for anything they didn't install (PC stream, PS5, game library, big consoles), and list only the emulators they have.
- Hotkeys must match what setup.py actually wrote. If they kept RetroArch defaults, rewrite the Retro Games card.
- PS5 card: Momiji = L1+R1+Start+Select menu; Chiaki = swipe edge for options, Back leaves.
- PC card: "Hold Select 1 s = Steam button" only if `back_button_timeout` was set; always include the black-screen tip.
- A/B note: say which layout this device uses.
- Back page: adult users may not want "Ask first"; drop it or the whole page. Gesture or 3-button navigation: check `settings get secure navigation_mode` (2 = gestures, 0 = buttons) and write the matching moves.
- Light background by default (printer friendly).

## Render
```bash
chromium --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 \
  --print-to-pdf=cheat-codes.pdf file://$PWD/cheatsheet.html
chromium --headless=new --hide-scrollbars --virtual-time-budget=8000 \
  --screenshot=preview.png --window-size=816,2112 file://$PWD/cheatsheet.html
```
Look at the preview before handing it over: each page must fit (the cards don't break across pages), and the footer sits on its own page.
