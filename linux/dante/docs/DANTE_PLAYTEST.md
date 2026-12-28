# Dante in the private Ultimate Linux playtest

The code in this directory has two uses. The standalone tests and observer have no roster entry. The optional adapter runs fighter 72 in the separate native Integration lab with its existing slot and a matching, locally compiled Dante pack. The public branch contains only code, tests, instructions and input data. It cannot run the game by itself.

## Move map

Read directions relative to facing. **236** means down, down-forward, forward. **214** means the reverse quarter circle. **623** means forward, down, down-forward. PP is both punches and KK is both kicks. The Linux controller keeps 15 previous samples and accepts the last motion direction for three extra ticks. Timings below count move ticks from zero and exclude freezes. Intervals include their first tick and exclude their last.

| UMvC3 action | Linux player input | Linux movement and contact |
| --- | --- | --- |
| Million Dollars, 236 + AA | 236 + PP, one bar | Grounded draw 0–12. Alternate pistol recoil every three ticks for 28 rounds at 12 through 93. Lower guns at 95 and finish at 119. Up to six fresh attack presses during [12,72) add one damage point to separate late rounds. The last round still knocks down. |
| Devil Trigger, 214 + AA | 214 + KK, one bar | Cross arms, open, transform, settle into the powered stance over 24 ticks. Starts a 600-tick install at tick 2. Adds one air jump, flight and two airborne attacks. Prototype tuning gives 12.5% power, one recoverable HP per 45 eligible ticks and suppresses positive meter gain for the active fighter. |
| Devil Must Die, 623 + AA | 623 + PP, three bars | Advance on ticks 4–9. First thrust on 10–11. A clean hit enables up to ten more passes six ticks apart. Turn during the brake, stay on the same side at a wall, charge on 66–69 and finish at 70–71. First miss, guard, armour or lost target goes straight to recovery 72–99. |
| Super jump and launcher | 1, 2 or 3 + HP, then up | All three down directions launch. HK instead sweeps. LP, LP, HP, HK is the intended air route. |
| Air Hike, Bold Move, Air Trick | Tap up in air, LP + HK, 22 + kick | Extra jump, short forward hop with a five-tick cancel, or vanish on 5 and return above the opponent on 12. Warp changes sides where there is room. No generic air dash. |
| Air Raid, Thunder Bolt, Vortex | Powered 214 + HK, airborne 236 + HP, airborne 623 + kick | Toggle flight, fire a horizontal bolt or spin forward. Air Raid can start from the ground. Exit restores falling. |

The level three keeps the expansion's eleven contact windows and native damage scaling. The original [UMvC3 command chart and move notes](https://w.atwiki.jp/umvsc3/pages/42.html) describe six hits, an enhanced barrage with unchanged hit count and a timed transformation. The [Dante player discussion](https://archive.supercombo.gg/t/smokin-sick-style-the-dante-general-discussion-thread/114223) also describes the repeated thrusts. These Linux timings, movement distances and balance values are provisional. Project Training notes directly observed the original launcher sequence, Crystal, Jam Session, Air Trick and Million Dollars. The other original commands came from the move list and written references. No frame timings were measured from original video.

### Weapons and branches

| Original command | Linux input | Branch |
| --- | --- | --- |
| Standing H, H or back H | HP, then HP or back + HP | Scatter Shot or Weasel Shot. Repeat HP. |
| S, H and crouching H, H | Launcher hit then HP, or sweep then down + HK | Clay Pigeon or Cold Shower. Down-forward + HK after a clean sweep can request Wild Stomp. |
| S or forward H after a shot | Down + HP or forward + HP during Scatter Shot, Clay Pigeon or Cold Shower | Prop Shredder or Stinger II |
| Forward H | Forward + HP outside throw range | Stinger. Tap HP for Million Stab from either Stinger. |
| Air H, H | Air HP, HP | Rain Storm, then air 236 + LK into Killer Bee |
| 236 L, M, H, S | 236 + LP, LK, HP, HK respectively | Multi-Lock, Crystal, Hysteric, Drive. Release LP for the salvo. Fresh LP after release gives Acid Rain. Fresh LK after Crystal gives Million Carats. Fresh HP after Hysteric gives Grapple. |
| 214 L, M, H | 214 + LP, either kick, HP | Reverb Shock, Revolver, Jet Stream. Fresh HP for Fireworks, HK for Crazy Dance. |
| 623 L, M, H | 623 + LP, either kick, HP | Twister then LP for Tempest. Volcano then either kick for Beehive. Jam Session on HP. |
| Air 236 L, M, H | Air 236 + LK, punch, HK | Killer Bee then LK for The Hammer. Hold the initiating punch for Air Play, release to fire. HP becomes Thunder Bolt while powered. Sky Dance on HK. |
| Assist types | Alpha, beta, gamma | Jam Session, Crystal, Weasel Shot |

The starting tick and duration of each follow-up come from `dante_windows` in [the move table](../ports/port/game/dante_moves.c). For instance Crystal accepts LK during [10,22), Hysteric accepts HP during [12,24), and Killer Bee accepts LK during [6,19). Weapon repeats stop after three repeats. A change to a different weapon remains available. Air Play and Multi-Lock release on the initiating button's release or automatically at the hold limit. Landing ends ordinary air specials. A hit, throw or team switch must not carry a pending command into the next move.

## Integration and checks

The adapter targets Integration 75c5870. Run [the overlay generator](../tools/dante_playtest.py) with the Integration source path, the new private Dante DAT path and a fresh output directory. Bind the output files read-only over their original paths for an isolated build. Mount the accompanying `ports/port` at `/dante`. The generator links the current controller and move table and pins the DAT size and CRC without changing the shared checkout.

[The timing binder](../tools/dante_motion.py) uses a private pose dictionary and the C-generated [index](../dante-index.json). [The native binder](../tools/dante_native.py) takes the original Dante sections, the compiled pose set, walk tracks and index. It emits new animation, pattern and rectangle sections. Group 7 has one cell per logic tick, required for the level-three recovery seek. Two spare group 8 sequences hold the transformed stance and flight. Do not pair this code with the older compressed animation groups. The index's unbound fields describe the standalone observer.

Run `bash ports/tests/check_dante.sh` from the source checkout with the port headers. Run `python3 -B tools/dante_motion_test.py` from the Dante directory for the independent, asset-free binder test. These tests cannot establish native hit counts or visual quality.

## Native input replays

In private Ultimate Versus on Linux i386, Dante fought a standing Haohmaru with 144 HP. Five bars were supplied before the inputs for hyper tests. No attack or opponent state was forced. Times below are replay samples. Hitstop and the host tick rate can move the input windows.

| Trial | Observed |
| --- | --- |
| Walk into contact, 623PP | Devil Must Die went from 3 hits and 15 damage to 11 hits and 48 damage. Both walls and a mirrored start also yielded 11 hits. |
| Block 623PP, then try from starting distance | One point of chip on guard. A miss caused no damage and recovered without chasing. Both consumed three bars. |
| Two bars, 623PP | No spend, dash or attack. The first native revision had dashed on rejection. |
| 236PP, then repeat with six fresh attack presses | 28 hits in each trial, 28 and 34 HP damage respectively. A separate guarded trial without tapping cost 7 HP. |
| 214KK, 214HK, air 236HP, air 623HK, 214HK | Installed, entered flight, fired Thunder Bolt, spun forward, exited flight and landed. |
| Walk into contact, 2HP on sample 60, up on 74, LP on 84 and 97, HP on 110, HK on 123 | Five damage events, 37 HP total. Before correcting the ascent the same inputs gave only two damage events. |
| Jump, HP, HP, 236LK, LK | Action IDs 15, 37, 59, 60 in order. Route recognition alone does not guarantee the dive lands. |
| Close 623HP | Ten hits. Air Trick into mirrored Jam Session also yielded ten. |

## Remaining playtest work

Validate damage and chip across opponent sizes and difficulty settings. Check flight ceilings, cross-ups, grounding on interruptions, throw tech, three assists and team hypers with human players. The adapter still uses frame-bound attack volumes for projectile moves. Homing, projectile clashes, persistence on interruption, the full transformed wardrobe, weapon-specific sound and exact UMvC3 invulnerability and bounce behaviour are unfinished. Keep the build offline.
