Hangad site source files (rebuilt Jan 1, 2027)
To restore after a lost workspace:
1. Clone rrebenque/hangad-site.   2. Unpack this folder to /home/claude/hangad.
3. python3 recover.py <repo>   (copies all finished cards, wallpapers, wall art, covers, PDFs and texts back out of the site)
4. python3 <repo>/tools/build_site.py <repo> ; python3 <repo>/tools/prune.py <repo> ; git diff should show dates only.
New card: add it to sets.json, then python3 render_cards.py <occasion> <id>.  Phone mockups: phone3/mocks.py.
art/ = card backgrounds without text (art/prompts.json = the ChatGPT prompts). cal27/art = calendar paintings Jan to Dec. mockups/scenes = green-screen photos.
