# RoadSight stress test — 7 December 2026

16 simulated users, all trips in the continental US, run against the live app (real routing, NWS forecasts, NOAA outlooks, station history, place search and shipped stop data) in a headless browser. Each run recorded what the app showed, how long it took, failed requests and console errors. No JavaScript errors occurred in any run.

| # | User | Trip | Used |
|---|---|---|---|
| 1 | Military PCS family | Fayetteville NC → Tacoma WA, Jan 4–12, pets, avoid weather | Planner, stops overlay |
| 2 | Tesla owner, 240 mi range | Los Angeles → Denver, Dec 10, avoid darkness | Planner (EV) |
| 3 | RV driver | Dallas → Chicago, Dec 9, 9 h days | Planner, stops overlay |
| 4 | Retired snowbird | Minneapolis → Phoenix, Dec 16, 5 h days, no night driving | Planner (outlook range) |
| 5 | Phone user, day trip | Seattle → Portland tomorrow | Itinerary, phone layout |
| 6 | College student | Boston → Miami, Dec 11, 14 h days | Planner |
| 7 | Family, national parks | Chicago → Rapid City → West Yellowstone → Salt Lake City, July | Itinerary, history, overlay |
| 8 | Evacuee | New Orleans → Atlanta, left 20 minutes ago | Itinerary, alerts |
| 9 | Desert summer | Las Vegas → Phoenix, July | History (heat) |
| 10 | Remote winter drive | Billings MT → Bismarck ND tomorrow | Itinerary, overlay |
| 11 | Time zone check | Flagstaff AZ → Albuquerque NM, June (Arizona has no DST) | Itinerary |
| 12–14 | Edge cases | Same origin/destination; arrive-by before leave + 16 h days; EV with 90 mi range | Planner errors |
| 15 | Metric user | Detroit → Cleveland → Buffalo, continue-on-arrival leg | Units, share link |
| 16 | Phone user, planner | Phoenix → San Diego, pets | Planner on a phone |

## Bugs (the app shows something wrong)

**Status: all seven fixed on 7 December 2026 and checked by rerunning the affected users.** Overnight stops now go to real towns, with a note if a day runs slightly over the limit. Time zones are pinned down where they change. Fires and alerts are described correctly. Past-years legs no longer say "forecast". A station up to 160 km away is used, with a note, before giving up. Departure changes that add night driving or long waits at a stop are no longer suggested. The grammar is fixed.

1. **Overnight stops land at random points when the daily limit is tight.** PCS trip: all six overnights were "Near Haralson, Georgia", "Near Wichita, Kansas" and so on, each with the note "Day N ends on a remote stretch with no town nearby", even on I-20 near Atlanta and I-35 near Wichita. The trip is 55 h of driving with 7 days × 8 h allowed. The rule that keeps later days within the limit pushes the earliest allowed stop past the latest one, so no town can be chosen. This is exactly the "arbitrary stop" behavior the planner is meant to avoid. Fix: allow a small overrun, add a day when the arrive-by date allows, or pick the nearest town with lodging anyway.
2. **Wrong time zone for planner stops near time zone borders.** PCS day 7: "Leave Near Baker, Oregon at 8:00 AM MST". Baker City is on Pacific time, so this is really 7:00 AM local, before sunrise ("Dark from about 8:00 AM"). Time zones are only sampled at 13 points along a route (about every 250 miles on this trip). Fix: look up each stop's own time zone (the NWS point lookup already returns it).
3. **Wildfires are described as weather alerts.** EV trip, legs 1–2: "Go, but drive with extra care. An official weather alert covers part of your route", but the only hazards are fires 0.8–2.8 mi from the route. The fallback explanation assumes an alert whenever the caution isn't from weather.
4. **Past-years legs say "forecast", with a missing space.** "No serious weather hazards are forecast for this leg.Typically 32°F to 59°F along the way." Seen on every far-out leg (PCS, snowbird, parks). This regressed in the NOAA switch.
5. **Station gap on I-35 in Oklahoma, with the wrong advice.** PCS leg 12: "Weather couldn't be loaded for part of this leg. There's no NOAA weather station close to part of this leg. Don't read this leg as clear; try again later." Retrying can't help. The nearest station to I-35 in Noble County is 93 km away, past the 75 km cutoff. Fix: fall back to a farther station with a "nearest station is 58 mi away" note, and drop "try again later" for this case.
6. **Suggested departure changes ignore the rest of the day.** EV trip: "Consider: stay 5 more hours at Rifle, CO Supercharger" to dodge 40 minutes of possible snow. With "avoid darkness" on, that would put the last 2 hours after dark. Student trip: "Consider: leave at 12:00 PM" to skip 30 minutes of possible snow, on a 9.5 h day, which means arriving around 10:30 PM. Time-shift suggestions should respect "avoid darkness" and the daily limit, and shouldn't suggest waits of hours at a charging stop.
7. **Grammar:** "In past years, strong winds was common here in July" (parks trip).

## Data quality

1. **Weather timeline labels are often county names without the word "County":** "Robeson, North Carolina", "Lee, South Carolina", "Hunt, Texas", "Hot Spring, Arkansas", "Marion, Alabama" twice in a row, plus "Itasca Township, Kansas" and "57 mi in". When the name lookup returns a county, the label should say "Robeson County" or use the nearest town.
2. **The wildfire list is noisy.** The EV trip listed "LAC-441477 Fire", "FU/MC/82N Fire" and "MTZ/BDC/85A Fire", code-named and likely tiny or prescribed burns. December fires also show on July trips (correctly labeled as current, but irrelevant). Filter out fires under a minimum size, and for trips weeks away, collapse the section.
3. **"Bad weather" in the route comparison reads like forecast hours on far-out trips.** The PCS table shows "about 17 h 8 min" to "about 34 h 17 min" of bad weather for January routes. These come from how often past years had snow or ice, not a forecast. Label them as typical, or show a percentage.
4. **Overnight picks favor tiny places.** Snowbird: "Chambers, Arizona — gas, 2 hotels" and "Stratford, Texas — 1 hotel", when larger towns along the same roads (such as Holbrook or Dalhart) are probably within reach; I didn't confirm their distances. Hotel count only nudges the choice. For short driving days there's room to prefer real towns.
5. **"Rush hour" is flagged everywhere:** leaving Billings at 8 AM, and nearly every planner break leg that starts between 3:45 and 6:45 PM in rural Arkansas or Kansas. Limit it to metro areas.
6. **"No outlook yet" is repeated on every weather card** for trips more than two weeks out. The leg-level box already says this.

## Usability

1. **Phones: the map is mostly covered.** The four overlay toggles and the "On the road when you pass" key cover most of the map and the destination pin on an iPhone-sized screen. They should collapse into a single "Layers" button on small screens.
2. **Phones: the route comparison table is cut off.** The "After dark" and crime columns are off-screen, and route names wrap to three lines. Use a stacked card layout on narrow screens.
3. **Planned trips become very long lists.** The 7-day PCS plan is 28 legs, because every break is a leg. Grouping legs under "Day 1", "Day 2" headings (collapsed by default) would make it scannable.
4. **Remote single-leg trips get nothing from the zoomed-out stops view.** Billings → Bismarck has no stops between legs, so the overview is empty. The remote-area driver most needs "longest stretch without gas: 68 mi" and similar gap warnings.
5. **Load times for planned trips** run 40–80 seconds, with 270–670 NWS requests each, because the planner checks several candidate routes. Progress is shown, but it's slow on a phone, and that request volume risks NWS throttling. Caching helps on repeat views only.

## Missing for particular users

- **EV owners (non-Tesla):** charging uses Tesla Superchargers only, with no "open to other EVs" filter and no other networks. Range doesn't account for winter cold or mountain climbs (I-70 over Vail Pass in December).
- **RV and truck drivers:** no vehicle height, weight or propane restrictions; no avoid-tolls option; no RV parks or campgrounds; wind warnings aren't tuned for high-profile vehicles.
- **Snowbirds and families:** no mountain-pass elevation or chain-law information (I-40 near Flagstaff, I-80 in Wyoming, I-90 Snoqualmie).
- **National park trips:** no park information (entrances, seasonal road closures such as Beartooth or Yellowstone's interior roads).
- **Students and budget travelers:** no fuel cost or toll estimate.
- **Evacuees:** "Hazardous: postpone this leg if you can" for a Flash Flood Warning is the wrong message when leaving is the point. Also, without a TomTom key there's no traffic, which is the main hazard in an evacuation. A leg already under way could say so ("you left 20 minutes ago").

## Worked well

- The planner handled every trip: 7-day cross-country, arrive-by dates, 5 h and 14 h days, avoid darkness (departure moves to 20 minutes after sunrise), pets, and EV.
- EV plans used real Superchargers with backups (Yermo, Cedar City, Richfield, Rifle, Silverthorne). The 90 mi range case was refused with a clear reason.
- Breaks landed at real exits with services (truck stops, food, gas), including service plazas such as Pawnee Nation Travel Plaza on the Cimarron Turnpike.
- NWS forecasts loaded for every near-term leg, the CPC outlook appeared for Dec 16–20 ("likely warmer and leaning wetter"), and past-years history covered July heat ("extreme heat likely, typically 66°F to 109°F") and January snow on I-80 in Wyoming.
- Arizona's lack of daylight saving time was handled: 9:00 AM MST + 5 h 32 min = 3:31 PM MDT.
- The edge cases gave clear errors. Units switching, the share link and continue-on-arrival legs worked.
- The Flash Flood Warning on the evacuation route was found and flagged.
