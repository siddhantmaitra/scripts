## Notebloc-recovery
Accesses Notebloc app's app.db, gets the in-app folder to actual image stored on filesystem mapping, then recreates it. 

This script was written to recover images from notebloc due to a botched app version upgrade


## Useful commands
```sh
uv add somepkg --script main.py     # updates inline metadata
uv lock --script main.py            # re-resolves and updates main.py.lock to match
uv lock --script main.py --upgrade              # upgrade everything
uv lock --script main.py --upgrade-package requests   # upgrade just one

uv run main.py                   # run with those exact pinned versions
```
