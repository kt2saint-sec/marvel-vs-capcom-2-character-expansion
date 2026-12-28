# Dante on the Linux port

**Standalone observer.** See the [playable Linux adapter and move map](DANTE_PLAYTEST.md) for the separate private build. The branch reserves ID 72 outside the live roster. The default build leaves the observer out. With `MVC2_DANTE_LAB=ON`, the native tick can generate action, collision, movement and meter requests for a test work. The observer has no renderer, playable slot or character data. It never changes a player's position, health, team order or meter.

I read the project’s private `PS3-REFERENCE.txt` Training observations and the [UMvC3 Dante command chart](https://w.atwiki.jp/umvsc3/pages/42.html). The notes report three advancing Crystal hits, ten lifting Jam Session hits and 28 Million Dollars hits for a bar. They also describe Air Trick crossing above the target and a launcher with four air hits. Those observations guide the tests. No video frames or measured startup data were available here. All timings, boxes, movement distances and 144-HP damage budgets below are provisional Linux design choices. Emulator wall time was never converted to game frames.

## Controls

Direction numbers face the opponent. 6 is forward, 4 back, 2 down, 5 neutral. PP means LP + HP and KK means LK + HK.

| Input | Action |
| --- | --- |
| LP, LK, HP, HK | Separate light and heavy punches and kicks on the ground or in the air |
| LP or LK after that limb's light connects | Medium punch or kick once per chain, including on a blocked hit |
| 1/2/3 + HP | Launcher |
| 1/2/3 + HK | Low heavy kick |
| 6 + HP | Stinger |
| 4/6 + heavy in throw range | Directional ground or air throw |
| LP + HK | Bold Move, including a permitted Bold cancel |
| PP, 4PP, KK | Forward dash, back dash, super jump on the ground |
| Tap forward or back twice | Ground dash |
| Tap up again in air | Air Hike, once normally or twice in Devil Trigger |

| Ground motion | LP | HP | LK | HK |
| --- | --- | --- | --- | --- |
| 236 | Multi-Lock | Hysteric | Crystal | Drive |
| 214 | Reverb Shock | Jet Stream | Light Revolver | Heavy Revolver |
| 623 | Twister | Jam Session | Light Volcano | Heavy Volcano |

Use 22K for Air Trick on the ground or in the air. In the air, 236P gives Air Play, 236LK gives Killer Bee and 236HK gives Sky Dance. During Devil Trigger, 214HK toggles Air Raid on the ground or in the air, air 236HP becomes Thunder Bolt and air 623K becomes Vortex.

Ground 236PP requests Million Dollars for one bar. During its mash window, up to six extra attack presses strengthen the late shots. Ground 214KK activates Devil Trigger for one bar when inactive. Ground 623PP requests Devil Must Die for three bars. An unavailable super does not spend meter or fall through to a normal.

After a clean launcher hold up or up-forward, then air LP, LP, HP, HK for four air contacts ending in knockdown. Only the launcher hit of Prop Shredder grants that jump. Ordinary super jump also accepts down then up within 15 samples. No air dash.

Tap and release A1 or A2 within 15 ticks to call the respective partner. 236+A1/A2 requests the corresponding one-bar snap. A failed snap or A1+A2 consumes the buttons. LP+LK and HP+HK on one tick request tags. A1+A2 requests a team hyper, adding eligible reserves while meter lasts. Use Start with LK held or the mapped taunt. Guard PP requests pushblock, direction plus heavy requests throw tech while the host window is open, and 412+attack requests recovery inside the host's roll window.

### Pistol spin

The grounded taunt uses request 72. A single press draws, spins and holsters both pistols in 58 ticks. Tap Start again with LK held, or tap the mapped taunt again, to continue spinning. A new press before tick 36 queues one more pass through ticks 16–35. Further taps during that pass can keep the spin going. Holding the key alone never repeats. The loop preserves the action serial and has no hit, projectile or meter cost. Interruptions discard the queued turn. The presentation timing is provisional. Art and player bindings stay separate.

## Follow-up contract

Frames start at zero on admission. Ranges include both ends and describe the button sample, before the one-tick wait for another button. A hit or block opens permitted normal, special, hyper and Bold cancels from impact until three frames remain. A jump requires an actual launch. Explicit follow-ups have their own windows. Hit stop buffers commands and freezes move clocks. Global pause freezes both. A hit, tech, KO, tag out or reset retires the action and queued commands. Crossing sides and entering or leaving defense clear input history. Landing clears air attacks. The incoming tag and assist persist through landing.

| Source | Frames | Input and result |
| --- | --- | --- |
| Standing HP | 9–18 | HP Scatter Shot, back HP Weasel Shot, forward HP Stinger |
| Launcher on contact | 8–17 | HP Clay Pigeon |
| Low HK | 9–18 | Low HK Cold Shower, down-forward HK on a downed target Wild Stomp |
| Scatter Shot, Clay Pigeon, Cold Shower | 5–14 | Low HP Prop Shredder, forward HP Stinger II, original heavy to repeat |
| Weasel Shot, Wild Stomp | 5–14, 6–13 | HP, HK respectively to repeat |
| Stinger, Stinger II, Million Stab | 9–20, 7–18, 3–12 | HP Million Stab |
| Air HP, connected air throw, Rain Storm | 8–16, 15–24, 5–16 | HP Rain Storm. During Rain Storm, 236LK Killer Bee |
| Multi-Lock release, Crystal, Hysteric | 4–15, 10–21, 12–23 | LP Acid Rain, LK Million Carats, HP Grapple respectively |
| Reverb Shock, Jet Stream, light or heavy Revolver | 9–20, 8–23, 7–19, 10–25 | HP Fireworks or HK Crazy Dance |
| Twister | 8–19 | LP Tempest |
| Light or heavy Volcano | 6–15, 9–20 | Either kick Beehive |
| Killer Bee | 6–18 | LK Hammer |
| Million Dollars | 12–71 | Up to six extra attack requests without another bar debit |

Hold the initiating punch for Multi-Lock or Air Play. Releasing that punch or reaching clock 45 fires. A repeated action can restart up to three times without closing the routes to other weapons. Bold Move accepts a special or hyper on frames 0–4. Devil Trigger lasts 600 unfrozen ticks. The private adapter handles provisional damage scaling, recoverable health and stronger late rounds. See the playtest notes for evidence limits.

## Native handoff

- [Controller](../ports/port/game/dante_controls.c) reads up to 15 earlier directions after native facing conversion. The final motion direction has three ticks of grace. 623 and 6236 beat 236. Valid specials beat normals and close throws. The [runtime](../ports/port/game/dante_runtime.c) keeps the first attack sample for one tick so an adjacent held button can finish PP or KK. Meter is checked again on admission.
- [Host observer](../ports/port/game/dante_host.c) uses physical work indices. It reads the real switch words, throw eligibility, reciprocal victim pointers, hit flags, team permissions and gauge. It starts assist and partner hyper requests on the landing callback. The next partner reads point inputs during DHC and holds its clock during incoming travel. A delayed request must use the native prepayment path once. A team request uses physical work bits. Never debit a second time at the flash.
- [Move plans](../ports/port/game/dante_moves.c) define each action's startup, active width, strike count, period, recovery, shape, reaction, damage, hit stop and cancel mask. Strike index `i` starts at `startup + i * period` for zero-based `i`. Sample `dante_pose` for facing-relative boxes and cues. Bind the approved art to each phase, including whiff, recovery, entry, taunt and win. Attack cues are proposals. Apply stop and damage only on a valid `dante_impact` receipt. Key projectiles by physical work and serial. On `destroy` retire the old serial before spawning its replacement.
- For a one-tick throw tap, keep the sampled direction and recheck native throw range on admission. A grip on frame 3 requires reciprocal catch links to the opposing point. It attaches without damage. A strike flag alone cannot confirm it. Losing the pair or switching victims cancels release. A successful release on 14 issues damage and detach once. A tech or interruption only detaches. `dante_place` computes bounded throw and tag positions. A tag transfers excess pushback to the attacker without a forced switch. Air Trick asks for a streak, disappearance and one warp on 12, above and behind the target where space permits. No invulnerability is assumed.
- All three hypers request the blue presentation. Intro requests run halo 0–2, dark 3–4, cut-in 5–9. Million Dollars proposes horizontal fire from 12. Devil Must Die suppresses strikes after its opener unless it hits cleanly. These observer requests alone cannot verify what the private Linux adapter actually renders.

## Controls importer and index

The importer takes [dante-controls.json](../dante-controls.json) only. Run these commands at the root of the Dante worktree with Python 3.11 and a C17 compiler.

```sh
python3 -B tools/dante_contract.py
python3 -B tools/dante_contract.py --check
(cd ../Importer && python3 -B -m tools.r21_import.handoff ../Dante/dante-controls.json)
```

The first command rebuilds [dante-index.json](../dante-index.json) after comparing the 43 flat commands byte for byte with the C emitter. The second compares both files without rewriting them. The shell test below also runs this comparison using its instrumented binaries. Neither command needs a game or a sprite pack.

The flat list assumes a free actor, clear history and sufficient meter. The emitter replays each input at both throw distances with trigger off, on and flying. The index adds contextual examples and host events. Its 86 IDs include `NONE`, command requests and six host states. A move's `id` is a local `DanteAction` and `request` is its C symbol. `controls_row` indexes the flat list from zero. `after` indexes the preceding action, with zero meaning free. Follow-up samples include `first` and `last`. The 42 boundary cases live in [dante_followups.inc](../ports/tests/dante_followups.inc) and run in both the index probe and runtime interruption tests.

The `span_fields` array describes each compressed pose row. Frame spans exclude their upper bound. Boxes are provisional local coordinates. Damage is a per-strike budget, counted once regardless of active width. Apply the runtime contact, release and interruption rules above before dispatch. `presentation_owner` redirects requests that share a track. A null owner needs no independent action track. Assist IDs are ordered alpha, beta, gamma.

The callback numbers refer to proposed `pl_work.h` table slots. Leave all native selectors unassigned. Never pass local request IDs as guest selectors. Reserve selector 6 for Iori's columns and 126 for the shared assist strike. The missing keys describe work to bind under the Linux profile, animation, frame box, hit box and hit data tables. They contain no game assets. Keep all artwork outside this code-only handoff.

## Reproduce

Run `ports/tests/check_dante.sh` at the worktree root for C17 tests with ASan and UBSan. The host bridge uses GNU C17 for native headers. Only the new code and tests are instrumented. The pad, throw and team routines are linked from the original sources. Pass a private writable directory as argument one for a read-only source mount.

In the local Linux i386 environment with SDL3 installed under `/opt/sdl3`, use an isolated writable build path.

```sh
cmake -S ports -B .dante-build/i386 -G Ninja -DCMAKE_PREFIX_PATH=/opt/sdl3 \
  -DBUILD_TESTING=ON -DMVC2_DANTE_LAB=ON
cmake --build .dante-build/i386 -j1 --target umvc2 test_dante_controls \
  test_dante_runtime test_dante_host test_team_commands
ctest --test-dir .dante-build/i386 -R 'dante|L16_commands' --output-on-failure
```

Pad scripts, injected lifecycle events and fixed rectangular targets are separate tests. They cannot verify visual contact, animation alignment, moving targets, hit stun, scaling, meter changes, camera behavior or actual playability. Keep the slot disabled pending user-supplied source and private visual verification.
