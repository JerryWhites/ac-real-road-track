# ac-real-road-track

A Claude Code skill that builds an Assetto Corsa track from a real road. You give Claude waypoints from Google Maps, and the skill walks it through the whole job in Python: real elevation and aerial photos, the road and terrain mesh, houses, trees, fences and poles. At the end it packs everything into a point-to-point track folder that AC loads. There's no Blender or ksEditor step.

The rules in it come from building one such track, and most of them are there because something broke once. A side-street stub whose mouth sat 28 cm above a banked carriageway launched the car, and one fence gap came back on four drives because each fix was made downstream of the real cause. The grass texture alone once took the frame rate from 88 to about 52.

## Install

In Claude Code, add this repo as a marketplace and install the plugin:

```
/plugin marketplace add JerryWhites/ac-real-road-track
/plugin install ac-real-road-track@ac-real-road-track
```

If you'd rather skip the plugin system, copy `skills/ac-real-road-track` into `~/.claude/skills/` and restart Claude Code. Either way, `kn5.py` needs numpy.

## What's inside

`SKILL.md` is the process itself. `kn5.py` reads and writes .kn5 files and round-trips every base-game track byte for byte. The two files in `references/` cover the kn5 format and the track folder (ui_track.json, surfaces.ini, timing gates, map.ini, AI lines), with a link or a measurement behind each claim.

The data steps use free Czech sources (ČÚZK, CC BY 4.0), so outside Czechia you'll need your own country's equivalents. Street View and other panoramas are only used as a reference for where things stand, and their pixels never go into a track.
