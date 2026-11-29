# A Space Dungeon and a Fiat: Inside Two Single-File Games from Awesome Fable 5.2

[中文](2026-11-29-fable-single-file-games.md) · [Project directory](https://github.com/fengyiqicoder/awesome-fable-5.2/blob/296bb55d28551a64952415c08779cdfd7cc5e899/README.md) · November 29, 2026

A space dungeon ships as 164,805 bytes of HTML. A racing game starring a Fiat Uno with a ladder strapped to its roof ships as 617,548 bytes. “Single file” tells you what the player receives, not how the author built it. Two small details make that distinction tangible: the room on the other side of a dungeon door and the sound of a tire clipping the curb.

![An overhead view of a dungeon room, left; the track ahead from the Fiat's hood, right](imgs/fable-single-file-games/previews.jpg)

*Frames from the directory’s [dungeon preview](https://github.com/fengyiqicoder/awesome-fable-5.2/blob/296bb55d28551a64952415c08779cdfd7cc5e899/assets/gifs/413.gif) and [racing preview](https://github.com/fengyiqicoder/awesome-fable-5.2/blob/296bb55d28551a64952415c08779cdfd7cc5e899/assets/gifs/329.gif), not screenshots from a playtest.*

## A deck is a recipe, not a saved map

In Kevin T. Ngo’s [Voidlight Depths](https://kevintngo.github.io/voidlight/), the [deck generator](https://github.com/kevintngo/voidlight/blob/f35432f8ae556da5a03ce948033d969b670d76e5/src/06_deckgen.js) takes a seed, a depth and a flag for boss levels. It lays out rooms, corridors and doors on a grid. If a layout fails, the generator tries another seed. After 60 unsuccessful attempts, it gives a simpler rule set up to 20 more tries. The download contains the rules for making decks; it doesn’t need a separate map for every possible route.

That separation matters to anyone who wants to change the game. To alter how corridors run, start with the layout generator. To change a wall’s surface, start with the [texture module](https://github.com/kevintngo/voidlight/blob/f35432f8ae556da5a03ce948033d969b670d76e5/src/02_tex.js). Only at the end does the [build script](https://github.com/kevintngo/voidlight/blob/f35432f8ae556da5a03ce948033d969b670d76e5/build.sh) join the modules in order. One branch produces a readable development page; the release branch minifies and packs the code into [index.html](https://github.com/kevintngo/voidlight/blob/f35432f8ae556da5a03ce948033d969b670d76e5/index.html).

## What the Fiat’s tires tell the synthesizer

In ViktorKav’s [Uno com Escada](https://viktorkav.com.br/apoio/uno-com-escada/fable/), consider what happens when a wheel touches the red-and-white curb. There’s no need for a recording of that particular corner. The [sound module](https://github.com/viktorkav/uno-com-escada/blob/48043ff29f7ba038083f327dc41d2c94cf64b0ef/fable/source/js/50_som.js) receives engine RPM, throttle position, gear, separate left and right tire squeal values, and how much contact the wheels have with grass, gravel or curb. The mix has distinct layers for engine, tires and road. Lifting off the throttle and accelerating through the same bend feed different numbers into the synth.

The graphics have their own division of labor. JavaScript modules describe the car, track and vegetation; GPU shaders handle such things as car paint, glass and shadows. The [builder](https://github.com/viktorkav/uno-com-escada/blob/48043ff29f7ba038083f327dc41d2c94cf64b0ef/fable/source/build.mjs) embeds the shader text and joins it with the game logic to make the [617,548-byte page](https://github.com/viktorkav/uno-com-escada/blob/48043ff29f7ba038083f327dc41d2c94cf64b0ef/fable/index.html). That figure is for the repository’s **fable** edition, not its other implementations. It measures the size of the file, not the cost of drawing a frame.

## What the directory can tell you

Our [November 16 audit](../2026-11-16/2026-11-16-awesome-fable-52-works-audit-en.md) counted 298 entries. The [November 28 snapshot](https://github.com/fengyiqicoder/awesome-fable-5.2/blob/296bb55d28551a64952415c08779cdfd7cc5e899/data/works.json) has **415**: 123 games, 56 3D worlds, 60 sites or tools, 19 films or animations listed with source, and 157 video-only entries. The first four groups add up to 258 with a project or source link, not 258 playable games.

A useful way to browse is to pick one detail you could imagine changing. Where does that door come from? What triggers that tire noise? Both projects let you follow the answer back to editable code. Neither finished file tells you how much the model did unaided, how many revisions the author made, or whether the same prompt would produce it again.
