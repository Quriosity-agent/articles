# Playing Emberwick: From a Broken Girder to the First Square on the Map

[中文](2026-12-06-emberwick.md) · Local playtest, December 6, 2026 · [Play online](https://xikhar.github.io/emberwick-demo/) · [Build tested](https://github.com/xikhar/emberwick-demo/tree/4bb37e759fa641f1f7154f3ab2af61da4b113302)

The first room in Emberwick is called **The Wake**. A girder hangs over a pit. Across the gap, a dull red lamp sits under a platform; below, ladders and a sloping root connect the two levels. Press the map key and all that height, shadow and texture collapses into a rectangle with a name. It's a useful distinction to notice in the opening minute: the scenery tells you where you might put your feet, while the map keeps track of where you've been.

![The Wake in the local build, showing the girder, ladders and lamp below the platform](imgs/emberwick/playing.png)

### What's inside the one-file build?

The [public checkout](https://github.com/xikhar/emberwick-demo/tree/4bb37e759fa641f1f7154f3ab2af61da4b113302) contains one HTML file of about 11.4 MB. An import map names 168 embedded JavaScript modules, including the renderer, input handlers, player controller and room definitions. Music is embedded as data too. The opening room starts as a 160-by-45 grid; the room code places girders, ladders and slopes at specific coordinates. “Procedural pixel” doesn't mean you get a random layout on every visit. This particular gap is where its designer put it.

### Keyboard controls

| Action | Default binding |
|---|---|
| Confirm a menu choice; interact | Enter; E also interacts in play, and Up / W doubles as up and interact |
| Move and direct | Left / Right or A / D; Up / Down or W / S |
| Jump and attack | Space or Z to jump; X to attack |
| Dash, flare and hook | C, V and F respectively; a binding does not guarantee the ability is available at spawn |
| Map and pause | M or Tab for the map; Esc to pause. Select Resume and press Enter to return |

### What actually worked locally?

I served the unmodified file from an external drive over a loopback HTTP connection and entered the game from Chrome's title screen. Holding Right moved the player's x-coordinate from 360 to 377. Pressing Space took the character off the ground: y went from 184 to 179 on the way up, then returned to floor level. The inputs were browser keyboard events. The game's own state readout supplied the measurements; no teleport or ability grants were used.

![The local Mosswake Yards map showing one of fifteen rooms visited and zero of fourteen lamps lit](imgs/emberwick/map.png)

Pressing M brought up the player marker, dotted outlines for unexplored space, and two tallies: **1/15 rooms** and **0/14 lamps**. Closing the map, pausing and resuming put the character back at the same spot. That's the scope of the playtest: the opening room responds to input and the menus return control. It wasn't a complete playthrough, and pressing X without a target didn't establish that an attack hit.
