# Sticky Detonator (H2 C8) -- step 4a, the yardstick (2026-12-23)

Tool: `python -u h2_sd_ttk_4a.py > reports/h2_sticky_detonator_4a.txt` (Legendary, every target body beside head --
no explosion can headshot, so head = body; the impact, the FREE burst and the STUCK victim as separate rows).

## Halo 4: MP vs _pve (diffed, H4EK)

The two weapons differ only in the projectile (and abandonment 12 / 10 s, the pickup sound):

| | MP `storm_sticky_detonator` | _pve `storm_sticky_detonator_pve` (every campaign map) |
|---|---|---|
| flight | 10 -> 15 wu/s | 24 -> 10 wu/s (gravity 0.25, range 20) |
| impact | 5 collision | 5 collision (one shared tag) |
| free burst | 75..240 explosion_large, 0.4-2.5 | 75..500 explosion_small, 0.4-2.5 (core 0.4) |
| attached burst | 75..240 explosion_large, 0.4-2.5 | 50..500 explosion_small, 0.4-2.0 (core 0.4) |
| attachments | + holiday sparks | -- |

Shared: trigger `double-latch-tether` (press = fire, NEXT press = detonate, stuck or in flight; arm 0.1 s, tether 0.3 s;
a stuck charge bursts by itself after 30 s), magazine 1 (4 / 6), recovery 1.0 s, reload_empty 58 fr (1.93 s), error 0.15
/ 0..0.4, aim 4/15 8/15. Sticks to everything (`attach`); energy shields bounce + burst at once (`after first bounce off
any surface`, timer 1e-6); liquid overpenetrate.

In Halo 4 the stuck victim takes the ATTACHED burst, whose top equals the free one: sticking gives no damage bonus.
Halo 2's plasma grenade: free 50..120 over 0.75-1.5 AND an attached slot 400 (radius 0, `explosion_attached`); whether
Halo 2 adds both to a stuck victim is not measured yet (B6: 'probably').

## Candidates (Legendary charges to kill; a core hit, body = head)

| row | impact | free burst | stuck victim | Elite minor / major / ultra | Brute | Hunter armour / skin |
|---|---|---|---|---|---|---|
| Halo 4 _pve own (Original) | 5 | 500 small | 500 | 1 / 1 / 2 | 1 | 4 / 1 |
| Halo 4 MP own | 5 | 240 large | 240 | 2 / 2 / 3 | 2 | 2 / 2 |
| **PLASMA GRENADE ratio, free (prov.)** x120/250 | 0 | 240 small | 240 | 2 / 2 / 3 | 2 | 7 / 2 |
| PLASMA GRENADE, STUCK kill (Halo 1's way) | 0 | 240 small | 742.9 | free 2/2/3, stuck 1/1/1 | 2 / stuck 1 | 7 / 2, stuck 3 / 1 |
| ROCKET ratio x200/240 | 3.75 | 416.7 small | 416.7 | 1 / 1 / 2 | 1 | 4 / 1 |
| ROCKET ratio, explosion_large | 3.75 | 416.7 large | 416.7 | 1 / 1 / 2 | 1 | 1 / 1 |
| FUEL ROD ratio x90/60 | 5 | 750 small | 750 | 1 / 1 / 1 | 1 | 3 / 1 |

One-charge thresholds (a core hit): Elite minor 255, Brute 250, Elite major / zealot / spec-ops 360, Elite ultra 720,
Hunter 400 (1600 in explosion_small on armour). The provisional 240 misses the Elite minor and the Brute by 15 / 10.

Peers (Halo 2, direct hits): Rocket 1-2 Elites, Hunter 2; Flak 1-3; Brute Shot 3-9 grenades; plasma grenade free 3
Elites, stuck 1.

The holes by the ROCKET ratio: recovery 1.0 s, magazine 1, ammo 4 / 8, reload 2.50 s (x1.293), flight 19.2 -> 10 wu/s,
range 20, autoaim 4 / 11.25, magnetism 8 / 11.25 (angles KEPT: Halo 1's rule), error and gravity Halo 4's.
Radius: plasma grenade ratio 1.0-2.59, rocket 0.44-2.0, fuel rod 0.4-1.67.

PICK: (waiting for the user)
