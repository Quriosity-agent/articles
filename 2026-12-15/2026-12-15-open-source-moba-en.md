# Looking for an Open-Source MOBA Like Dota 2 or League? I Ran Two 5v5 Bot Matches

[中文](2026-12-15-open-source-moba.md) · December 15, 2026 · [Play in a browser](https://claudeoflegends.com/) · [Source code](https://github.com/killian01/claude-of-legends)

On tick 22,763, Team 0’s base disappeared. Team 1’s still had 3,000 HP. I reset the seed to 42 and let ten bots play again. Same winner, same finishing tick, same remaining health. Neither match needed a browser or a single rendered frame.

That’s why **Claude of Legends** is my first pick for someone looking for an open-source game with the three-lane rhythm of Dota 2 or League of Legends. Take away the graphics and ask a simple question: do the waves still advance, and can a team actually win?

![A team fight in the central plaza of Star Orchard, with the ability bar below and minimap at right](imgs/open-source-moba/match.webp)

*[Gameplay screenshot from the project](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/docs/screenshots/match.webp), not a recording of the headless tests.*

## Four repositories for four different jobs

| Goal | Start here | What to check first |
| --- | --- | --- |
| Play three-lane 5v5 or write a bot | [Claude of Legends](https://github.com/killian01/claude-of-legends), TypeScript and Three.js | MIT code. See [CREDITS](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/CREDITS.md) for models and art. |
| Study Unity networking, rollback and ability editing | [NKGMobaBasedOnET](https://github.com/wqaetly/NKGMobaBasedOnET), Unity, C# and ET | [MIT code](https://github.com/wqaetly/NKGMobaBasedOnET/blob/HEAD/LICENSE). The documented stack uses Unity 2020.3.12 LTS and .NET Core 3.1 on the server. |
| Prototype a third-person 3D arena | [Tartarus Arena](https://github.com/BartekZawadzki/TartarusArena), Unreal Engine 5.8 and C++ | The project’s own code is MIT. The Paragon characters, environments and animations in the footage are separate. |
| Read battle code from a commercial MOBA that shipped | [Prime World](https://github.com/nival/Prime-World), Nival’s in-house engine, mostly C++ | Only the battle side was published. A [custom noncommercial license](https://github.com/nival/Prime-World/blob/main/LICENSE.md) makes this a source-available reference. |

None of these is the source code of Dota 2 or League. The first three offer open-source code. The fourth illustrates why finding a game on GitHub tells you little about whether you can ship it yourself.

## Play a match first

[Claude of Legends](https://github.com/killian01/claude-of-legends#quick-start) has 11 champions, three lanes, jungle camps, fog of war, an item shop and neutral objectives. A minion wave reaching a tower gives you an opening to take it, push deeper and eventually destroy the enemy Sanctum. Start with practice against bots on the [game site](https://claudeoflegends.com/). The project also offers online queues and private lobbies. I didn’t test public matchmaking.

For a local graphical session, the project specifies Node.js 22 or newer and pnpm. Run `pnpm install` and `pnpm dev` from the repository root, then open `http://localhost:5173`. Practice needs no separate match server. For multiplayer, run `pnpm server` in another terminal; the default port is 8787.

## Who decides when a tower falls?

Three.js draws the battlefield. The [TypeScript simulation](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/src/sim/sim.ts) advances movement, attacks and building deaths at 20 fixed ticks per second. In online play the server has the final say. The frame on which a client shows the explosion doesn’t decide who won.

The [bot policy interface](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/src/sim/policy.ts) also defines what a bot can know. It takes an observation limited to team vision and a source of randomness, then returns an action. A policy that waits for a wave before attacking a tower needs no renderer changes. It shouldn’t know about an enemy still hidden in the brush, either.

![The Academy bot editor with a build order and sparring controls](imgs/open-source-moba/academy-wave.png)

*The project’s [Academy screen](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/docs/screenshots/academy-wave.png). Try changing an item build and comparing matches before rewriting a decision rule.*

## Reproducing both matches

I used Bun 1.4.4 to call the simulation directly at [commit 3a67f0e](https://github.com/killian01/claude-of-legends/tree/3a67f0e349db78409646501f4ef48319ab0acb00). The built-in [houseSeats](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/src/sim/content/bots/house.ts) function picked five champions, lane assignments and play styles per side. I attached a bot to each seat. Run the following TypeScript twice from the repository root. The 72,000-tick cutoff is my timeout, not a game rule.

```ts
import {Sim} from "./src/sim/sim";
import {houseSeats} from "./src/sim/content/bots/house";
import {attachBot} from "./src/sim/content/bots";
const s = new Sim(42);
for (const team of [0,1]) {
  for (const p of houseSeats([],s.rng)) {
    const u = s.addChampion(team,undefined,p.championId);
    s.seatLanes(u.id,[p.lane]);
    attachBot(s,u.id,p.bot);
  }
}
while (s.winner === null && s.tickCount < 72000) s.tick();
console.log(s.winner,s.tickCount,s.time);
console.log([...s.units.values()].filter(u=>u.kind==="sanctum").map(u=>[u.team,u.hp]));
```

Team 1 won both runs on tick 22,763, or **18 minutes and 58.15 seconds of game time**. That isn’t wall-clock time. The two runs weren’t independent samples either. They show that this setup reached a win condition and reproduced those specific outcomes with the same seed. They say nothing about champion balance, ten human players on a server or reconnection after a drop.

A more interesting next experiment would change one decision: when should the jungler leave a camp to save the middle tower? Hold the lineups and seed fixed. Record when the tower falls, how much income the jungler gives up and who wins. Then switch sides and repeat across more seeds. An external program can take over one seat through the [headless training interface](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/headless/README.md) without launching a 3D client.

## When to choose another project

**For a hit that appears to land and then gets undone, look at NKGMobaBasedOnET.** A client can predict an action immediately for responsiveness. A conflicting server result calls for rollback and replay. [This project](https://github.com/wqaetly/NKGMobaBasedOnET) combines prediction and rollback with ability behavior trees shared across client and server, plus a visual editor in Unity. I’d trace one ability from keypress to confirmed outcome before committing to its older toolchain.

**For a camera over the hero’s shoulder, look at Tartarus Arena.** Conquest has three lanes, towers, inhibitors, jungle camps and cores, with bots and LAN play. Read the [asset setup guide](https://github.com/BartekZawadzki/TartarusArena/blob/HEAD/docs/USING-PARAGON-ASSETS.md) first. Cloning the repository won’t give you the cast of the trailer. Allow time for acquiring, importing or replacing those assets.

**For the boundaries of a commercial game, look at Prime World.** Nival separated castle management from battle. The public repository puts battle code in `pw` and a compiled battle client and editing tools in `pw_publish`. Compare that with a small project to see how designers can tune combat data without rewriting the rules for every adjustment.

With one weekend to spare, I’d change a single bot decision in the browser game. Comparing the same matchups before and after the change would tell me more about what makes the game fun than building ten new champions.
