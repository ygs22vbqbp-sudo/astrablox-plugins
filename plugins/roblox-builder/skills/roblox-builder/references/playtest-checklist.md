# Playtest checklist

Run the game before saying it works. Screenshots show how it looks; these checks show whether it works.

## Always

- [ ] The output log has no red errors after 30 seconds of play (`get_console_output`).
- [ ] The player spawns on a floor, not inside or under something, and can walk away from the spawn.
- [ ] Every area the player should reach is reachable (jump heights ≤ about 7 studs with default settings, gaps ≤ about 12).
- [ ] Every screen opens, does what its buttons say, and closes. Clicking empty space doesn't close a panel by accident.
- [ ] Nothing important is invisible on a phone-sized screen (check one capture at a narrow size).
- [ ] Every playtest you started is stopped.

## When the game has…

- **Currency or items:** earn some, leave, rejoin: it's still there (saving works). Spend some: it goes down on the server too.
- **Kill bricks / hazards:** touching one resets the player; nothing else kills by accident.
- **Checkpoints:** dying returns you to the last one; you can't skip ahead by touching a later one.
- **Shops:** buying with too little money fails with a message; buying works once and charges once.
- **Combat:** hits register at the range shown, cooldowns hold, damage happens on the server.
- **NPCs / enemies:** they find a path around obstacles and don't get stuck on doors or stairs for long.
- **Vehicles:** you can get in, drive, get out; the car doesn't flip on every bump.
- **Trading:** both players must confirm; items move once; leaving mid-trade cancels it.
- **Effects:** capture the effect while it's supposed to be playing. "The code looks right" is not proof it shows.

## Movement trace

For anything the player controls (a character controller, a vehicle), record a short trace while it moves:
frames with motion, frames with none, the biggest jump between frames. A smooth trace plus a screenshot is proof;
a screenshot alone is not.

## Reporting

List each check with how you ran it and what you saw. Mark anything you couldn't run as not checked, with the reason.
