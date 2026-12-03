# ENDING: the thirteenth minute and egg-wide strings

Written by Gemini 4 Neon from the brief of `../15-THIRTEEN-MINUTES.md`, reviewed against `../01-LORE.md`. The twelve minute rows of the board table are copied verbatim from each zone card (one source of truth: the card).

## Strand's eighth tape

[micro-cassette click; low cab hum]

Dr. Imogen Strand. Tape eight. Cab of run 047. I rode up front to keep a hand on it.

[pause]

In October 1983 I sent a memo to Lodestar. The old Atmospheric tube lies directly beneath the Zero Line. When we put the Carrier on the track, the tube answered it at Ambrose Vayle's Departure Note, low C, felt rather than heard. I logged the fault. Lodestar kept the bypass to save eleven months on the schedule.

[Three-Tone chime through cab glass; relay clicks]

ZERO cannot record a failed run. There is no code for one. Until the train logs an arrival, ZERO keeps re-issuing the 23:47 departure and holds the station on boarding.

[pause]

Every layer here refused to let something end. Vayle would not let death close his line. Dellinger insisted on a railway that is never late. Lodestar would not move its schedule. And I climbed into this cab because I would not give up control.

[air valve hiss; cab doors begin to close]

The run cannot complete while anyone on board is still holding on. ZERO needs a fare surrendered at the gate before it can clear the run. Whoever finds this tape, put down what you are carrying, because the doors are closing and I-

## Terminus: the ending, in order

1. The team enters the green-and-cream platform past the hanging clock stopped at 23:59:59, where the 23:47 waits at the second platform with open doors and every passenger standing, 312 pairs of footprints facing the track plus numbered hero prints from 313 onward, a sepia train projected on the screen wall, and the Departure Note humming low through the floor.
   - Board line 1: `047 - TERMINUS`
   - Board line 2: `FARE VALIDATION REQUIRED`
   - Voice: "The 23:47 Zero Line service is now boarding. The time is 23:47. The time is 23:47."
2. Under the hanging FARE VALIDATION sign, the Pack-a-Punch machine on its post lights its brass slot as ZERO's ticket gate, waiting for each living player to surrender a fare.
   - Prompt: `Hold Use to surrender upgraded weapon`
3. Each living player places a Pack-a-Punched weapon into the ticket gate, which takes the weapon with a dry punch click and holds it until the service clears.
   - Prompt: `Hold Use to surrender upgraded weapon`
   - Gate confirmation: `FARE VALIDATED`
4. As soon as every living player has validated a weapon, the pneumatic doors of all six cars slide shut together along the second platform and lock.
   - Board line: `047 - DOORS CLOSED`
5. Over the platform speakers, the Three-Tone plays one note lower than ever before, dropping onto the Departure Note until the low vibration in the masonry cuts out.
   - Player-facing line: None.
6. The split-flap board above the platform rolls through its plates and stops on the arrival record ZERO could never print.
   - Board line: `047 - ARRIVED 00:00`
7. The hanging Terminus clock steps past 23:59:59 to 00:00:00, and every stopped clock across Station 0 strikes midnight in one outward wave.
   - Tab line: `00:00 - SERVICE ARRIVED`
8. Through the PA, spliced clips of Evelyn Marsh's booth recordings assemble the one sentence she never recorded.
   - Voice: "This service has now arrived."
9. Across every district, the signal-amber glow fades from the eyes of the dead as they stop where they stand and sit down on the tiles, benches, and stairs.
   - Player-facing line: None.
10. The ticket gate returns each player's weapon unpacked, grants every perk, fades the sepia projection from the screen wall, and begins one quiet round with no dead.
    - Board line: `047 - PLATFORM CLEAR`
11. The "Arrived" calling card unlocks for every player who completed the thirteen minutes.
    - Calling card title: `ARRIVED`
    - Calling card subtitle: `Run 047 logged at Halcyon Plaza, 00:00.`
12. When the quiet round ends, the match continues in a hushed station as the departure board flips to its closure state and the Night Inspector's ledger falls open on its own.
    - Board line: `NEXT SERVICE: NONE SCHEDULED`
    - Tab line: `00:00 - SERVICE ARRIVED`

## Egg-wide strings

| Key | Text | Where shown |
| :--- | :--- | :--- |
| `token_name` | Zero Token | HUD / Inventory |
| `token_tab_header` | ZERO TOKEN | Tab screen |
| `token_tab_zero` | MINUTES 0 / 12 (23:47) | Tab screen |
| `token_tab_progress` | MINUTES %d / 12 | Tab screen |
| `token_tab_13th_locked` | 00:00 TERMINUS: LOCKED | Tab screen |
| `token_tab_13th_unlocked` | 00:00 TERMINUS: BOARDING | Tab screen |
| `token_pickup_prompt` | Hold Use to take Zero Token | Token booth prompt |
| `token_pickup_tab` | Brass HRT disc; bar missing; takes twelve notches. | Tab screen |
| `board_2348_l1` | 047 · DUE 00:00 · NOW 23:48 | Departure board (line 1), card `cordon` |
| `board_2348_l2` | INCIDENT CAUSE · CARRIER | Departure board (line 2), card `cordon` |
| `board_2349_l1` | 047 · DUE 00:00 · NOW 23:49 | Departure board (line 1), card `fare_hall` |
| `board_2349_l2` | INAUGURATION · CONCLUDED | Departure board (line 2), card `fare_hall` |
| `board_2350_l1` | 047 · DUE 00:00 · NOW 23:50 | Departure board (line 1), card `arcade` |
| `board_2350_l2` | LOST PROPERTY · ACCOUNTED | Departure board (line 2), card `arcade` |
| `board_2351_l1` | 047 · DUE 00:00 · NOW 23:51 | Departure board (line 1), card `signal_cabin` |
| `board_2351_l2` | LEVER 47 RESTORED TO DANGER | Departure board (line 2), card `signal_cabin` |
| `board_2352_l1` | 047 · DUE 00:00 · NOW 23:52 | Departure board (line 1), card `police_post` |
| `board_2352_l2` | FIRST FARE VALIDATED | Departure board (line 2), card `police_post` |
| `board_2353_l1` | 047 · DUE 00:00 · NOW 23:53 | Departure board (line 1), card `car_barn` |
| `board_2353_l2` | NIGHT FOREMAN CALL COMPLETE | Departure board (line 2), card `car_barn` |
| `board_2354_l1` | 047 · DUE 00:00 · NOW 23:54 | Departure board (line 1), card `converter_hall` |
| `board_2354_l2` | BYPASS FEED ISOLATED · DARK | Departure board (line 2), card `converter_hall` |
| `board_2355_l1` | 047 · DUE 00:00 · NOW 23:55 | Departure board (line 1), card `exchange` |
| `board_2355_l2` | CORE SEATED · MANIFEST TORN | Departure board (line 2), card `exchange` |
| `board_2356_l1` | 047 · DUE 00:00 · NOW 23:56 | Departure board (line 1), card `shelter7` |
| `board_2356_l2` | SHELTER 7 · ALL CLEAR | Departure board (line 2), card `shelter7` |
| `board_2357_l1` | 047 · DUE 00:00 · NOW 23:57 | Departure board (line 1), card `boneyard` |
| `board_2357_l2` | LIVERY MARKING COMPLETE | Departure board (line 2), card `boneyard` |
| `board_2358_l1` | 047 · DUE 00:00 · NOW 23:58 | Departure board (line 1), card `vault` |
| `board_2358_l2` | BELLOWS PRESSURE RELEASED | Departure board (line 2), card `vault` |
| `board_2359_l1` | 047 · DUE 00:00 · NOW 23:59 | Departure board (line 1), card `parlour` |
| `board_2359_l2` | CAPSULE NO. 12 OPENED | Departure board (line 2), card `parlour` |
| `board_terminus_armed_l1` | 047 - DUE 00:00 - TERMINUS | Departure board (line 1) |
| `board_terminus_armed_l2` | PROCEED TO FARE VALIDATION | Departure board (line 2) |
| `egg_tab_header` | THE THIRTEEN MINUTES | Tab screen |
| `egg_tab_summary` | Run 047 left Halcyon Plaza at 23:47 and never logged 00:00; finish what each district left undone. | Tab screen |
| `gate_not_ready` | All living passengers must stand at the Terminus before fare validation. | Ticket gate prompt |
| `gate_player_downed` | Fare validation paused: revive the downed passenger to close the doors. | Ticket gate prompt |
| `calling_card_title` | ARRIVED | Calling card / Unlock banner |
| `calling_card_subtitle` | Run 047 logged at Halcyon Plaza, 00:00. | Calling card / Unlock banner |
| `egg_tab_complete` | 00:00 - SERVICE ARRIVED | Tab screen |
