# RoadSight

See the weather, hazards and alerts ahead on every leg of your drive.

RoadSight is a road trip risk and hazard checker that runs entirely in your browser. Add an origin, any stops, and a destination; set when each leg starts (or let it continue on arrival from the last leg); and get the forecast and road hazards for the times you'll actually be driving each stretch.

## Features

- **Route planner:** answer a few questions (origin, destination, leave and arrive-by dates, least and most driving per day, number of stops, electric vehicle and range). Optionally avoid significant weather, driving in darkness or high-crime areas. The planner:
  - fills in anything left blank and explains anything that makes the trip impossible
  - compares the routes it finds and labels the fastest, shortest and safest; pick any route from the list (or tap a label) to see the plan for it
  - by default plans **overnight stops only**: towns with hotels where each day ends. For an electric vehicle, it prefers towns close to a Tesla Supercharger and shows the nearest one and how far it is, so you can drive over and charge; the plan says which days are longer than one charge. Tick **Plan stops between overnights** to also get breaks and charging stops, as below
  - with that ticked, splits the drive into days and places overnight, charging (Tesla Supercharger) and break stops. Breaks go to exits with food or gas (preferring truck stops, service plazas and exits with both), or rest areas; overnight stops go to exits with hotels, preferring those with several. If you tick **I'm traveling with pets**, overnight stops go to exits with pet-friendly chain hotels wherever one is close enough to where the day should end (the plan says when none is), and the map's pet-friendly lodging filter turns on. Each stop lists what's there. Stops are never at a random point on the road; if a long stretch has nowhere suitable, the plan says so
  - with **avoid high-crime areas**, keeps overnight, break and charging stops out of the crime overlay's two darkest shades (300 or more violent crimes per 100,000 people a year; the US county median is about 200), even if that means ending a day a little earlier or later, and prefers the calmest county among the rest. Only if there is no such stop within reach does it use one there, and the plan says so. Driving through high-crime counties also counts against a route, most of all at 550 or more, and the planner will suggest a route up to 20% longer to avoid them (12% otherwise). Stopping in one still counts the most
  - with **avoid high-crime areas**, asks **keep or swap** when a place not far along the route (within about 90 minutes of driving for an overnight stop, an hour for a break) has a clearly lower crime rate but costs something else. It shows both counties' rates and the trade-off: a day over the driving limit, a later arrival, more driving after dark or in bad weather, fewer hotels, no pet-friendly hotel, or a farther Supercharger. Each alternative is checked as a full schedule with only that stop moved, either answer can be undone, and an unanswered question is pointed out before the plan is used. Charging stops aren't included
  - for an electric vehicle, overnight stops are always towns with hotels (never just a charger), chosen close to a Supercharger, which is listed with its distance so you can charge before bed or before leaving; with stops between overnights ticked, it also plans each charging hop to arrive with about 20% range left, and prefers chargers where another one further on is still reachable on the same charge, in case the first is out of service. Each charging stop lists its backup, and the plan warns about any charger without one
  - sets departure times, moving them when the forecast shows bad weather, and lists the legs that need attention
- **Address search:** street addresses are looked up in US Census address records and OpenStreetMap (Photon, then Nominatim when the others miss). Census spots are estimates, so they are replaced by the surveyed point from the US DOT [National Address Database](https://www.transportation.gov/gis/national-address-database) where it has one; otherwise the stop is marked as estimated. Any address's pin can be moved by hand (**Move the pin** on the stop, with a satellite view) or corrected by pasting coordinates; Google Maps still gets the address itself. Sending a leg with an estimated end to Google Maps first shows a warning that offers to set the pin. Apartment numbers and a business name in front are ignored; pasted coordinates work too.
- **Send Leg to Google Maps:** a button on every leg, open or collapsed. On a detour, safer route or planned route, it adds one point on the chosen road to steer Google onto it.
- **Military base gates:** a leg that ends or starts inside one of 32 listed US bases goes through that area's usual gate, and so does its Google Maps link. The leg names the gate, with its hours, the date they were checked, visitor notes and the base's official page, and lets you pick another gate or turn it off. At other bases it says the main gate isn't known instead of guessing. If the router can't use a gate, the leg falls back to the ordinary route and says so.
- **Share links:** **Share trip** creates a link holding the whole trip (stops, times and route choices), so it opens on any device without an account.
- **Trip at a glance:** one line at the top says which legs are good to go and which need a closer look, and names anything that couldn't be checked. Legs start collapsed unless one has a serious problem.
- **Weather line on collapsed legs:** temperatures and sky, with color-coded words for snow, rain, ice, storms, fog, wind, heat, cold and official alerts. Clicking it opens the leg at its weather.
- **One-line sections:** inside a leg, each topic is one line that opens for the details. Sections with a problem open by themselves and move to the top, and ones that couldn't be checked say so.
- **Edit stops:** one button shows the controls to move, remove and add stops, and hides them again when you're done. They also show while a trip still has an empty box.
- **Itinerary:** origin, stops and destination with search, reordering and time zones. Search suggests US cities and towns instantly as you type, from a list that ships with the app, then adds addresses, landmarks and zip codes from the online search. Street addresses (starting with a house number) are also looked up in the US Census address records, which have many house numbers OpenStreetMap lacks; that match is listed first. Legs can be collapsed to a one-glance summary. Each leg either departs at a set time or continues on arrival after an optional stop.
- **Weather along each leg:** hourly National Weather Service forecasts at about a dozen points, timed to when you'll pass them, for the next 7 days. Hazards use the NWS's detailed grid data: snowfall, ice accumulation, wind gusts, visibility, temperature, chance of precipitation and weather type.
- **Legs more than 7 days out:** no hourly numbers and no go/delay advice. Instead, each leg shows, clearly labeled as an outlook and not a forecast:
  - the NOAA Climate Prediction Center 6–10 or 8–14 day outlook as a trend, such as "Likely colder and wetter than normal" (outlooks reach about 14 days ahead)
  - past years at NOAA weather stations near the route: how often snow, rain, icing, freezing temperatures and strong wind occurred in the same week of the year over the past 10 years, including how often snow fell anywhere along the leg. Where station coverage is thin (wind is only recorded at larger airports, and ice is estimated), the leg says so.
- **Road conditions by road:** each highway on the leg, with forecast hazards such as snow, ice, fog, wind, storms and heat. With a free TomTom key, reported closures, crashes and roadworks are added.
- **Advice panel:** a recommendation for each leg (go, delay, leave earlier, take another route or postpone), hazard-specific driving tips, breaks and a pre-trip checklist.
- **Safer options:** alternate routes and departure times that avoid hazardous stretches, with one-click switching.
- **Official alerts:** active US National Weather Service warnings along the route.
- **Severe weather alert overlay (toggle):** areas under Severe or Extreme National Weather Service alerts, drawn on the map. If a leg passes through one while it's in effect, the overlay turns on by itself and the leg shows a red warning with the alert, when you're in the area and how long it lasts.
- **Construction and closures:** road closures, lane closures, detours and work zones on your route during your travel window, in driving order, with dates, reduced speed limits and whether workers are present. Data comes from state work zone feeds (WZDx) and, with a TomTom key, TomTom roadworks. Work zones going the other way or on crossing roads are left out. A full closure when you pass marks the leg. Traffic cones mark work zones on the map, and closures pulse.
- **Detours around road closures:** when a road closure (from a state work zone feed or TomTom) is in place on a leg when you'd pass, the leg keeps showing it and offers up to two detours that stay clear of the closed stretch, with the extra time and distance, **Show on map** and **Use this detour**. Detours are found by routing around points to either side of the closure, so official signed detours can differ.
- **Wildfires near the route:** current fires within 25 miles, with size, containment and distance, from the National Interagency Fire Center. They are also marked on the map.
- **Official sources:** the agencies covering each leg, emergency services first. That means each county's sheriff, fire and emergency management, then state patrol and road reports, then National Weather Service forecast offices, with links to their pages and social accounts.
- **Map overlays** (all in one **Layers** button at the top right of the map, which shows how many are on and flags a severe weather alert on your route):
  - Weather & road effects (on by default): animated weather on the road, construction cones and work-zone stripes, and reported incidents, with a key at the bottom of the map. Construction cones close together on screen merge into one cone with a count, which splits apart as you zoom in (click it to zoom there); road closures and severe incidents always keep their own marker, and the work-zone stripes always show.
  - Severe weather alert areas (toggle).
  - Stop markers (A, 1, 2… B): click one to scroll the trip panel to that stop, which is briefly highlighted.
  - **My location** (the target button under the zoom buttons): a blue dot for where you are, with a circle for how precise the fix is and a direction cone while moving. The map follows you until you drag it; tap the button to recenter, and again to turn it off. Hovering the dot shows how far you are from your route. The browser asks for permission the first time; your location is not saved or sent anywhere.
  - Day markers on multi-day trips ("Day 1", "Day 2"…) where each day's driving starts; click one to zoom to that day.
  - Suggested alternate routes.
  - County violent crime overlay (toggle), from the FBI's 2024 and 2025 reports. Pointing at a county shows its rate, how much of its population the reporting agencies cover, and the largest city that didn't report. A dashed outline marks a county where recent reports are missing, incomplete or not believable, so an older figure (2014 and 2016) is kept.
  - Tesla Superchargers near the route (toggle). Chargers close together on screen share one pin with a count, which splits apart as you zoom in.
  - Stops & services (toggle): gas, food, lodging, truck stops, rest areas and service plazas within about a mile of the route, grouped by exit so one marker shows what each exit offers. Filter by type, with a **Pet-friendly only** option for lodging that keeps chains whose policy accepts pets at all or most locations (Motel 6, Red Roof, La Quinta, Home2 and Homewood Suites, Candlewood, Extended Stay America, Drury, Kimpton, Sonesta, Aloft); fees, size limits and individual hotels vary. Exits close together on screen merge into one marker with a count, spread evenly along the route (between stops too) and split apart as you zoom in (click one to zoom there), the same way as construction cones. Each group shows one icon per reason to stop that it offers: fuel (a truck stop if there is one), food, lodging, and a rest area or service plaza. Zoomed in on an exit area (zoom 12, where the exit's surroundings fill the view), every place gets its own marker at its exact location (click for its name, when you'd reach it and directions); places so close their icons would touch (often the same building or plaza) share one small marker with an icon for each kind of service there and a count, and list themselves when you click it zoomed in; zoomed out to the whole trip, the stops between legs also get a marker summarizing what's within about 2 miles. Groups never cover the trip's own stop markers. Click a marker for names, when you'd reach it and directions. The places ship with the app (no live map server needed).

## Trying changes before they go live

A preview copy of the app can be published next to the live one without changing it: `tools/make_preview.sh BRANCH` builds `preview/index.html` from a branch (reading the same data files), and once it is pushed to `main` it is served at https://kdbotabara.github.io/RoadSight/preview/ with a "Preview version" tag in the header. The live page at https://kdbotabara.github.io/RoadSight/ is unchanged until that branch is merged. The preview shares saved trips and settings with the live site, since both are on the same address in the same browser.

## Using it

Open `index.html` in any modern browser. There's nothing to install and no account is needed. Your trip and settings are saved in your browser.

While a trip is loading, a small tag on the map lists what is still on its way (weather, weather alerts, construction, wildfires, official sources, place names, safer routes and detours) and shrinks as each one arrives. It disappears once everything has loaded. On computers it sits next to the zoom buttons; on phones it sits in the bottom-left corner of the map in a short form ("Loading weather +3…").

On phones (screens 700 px wide or narrower) the header is compact, the weather & road effects key sits inside the Layers panel to keep the map clear, and the route planner opens full screen with the route comparison shown as cards. Wider screens are unaffected.

Optional: add a free [TomTom API key](https://developer.tomtom.com/) under **Traffic data** for live incidents and closures. The key is stored only in your browser.

## Data sources

| What | Source |
| --- | --- |
| Place search | US cities and towns from the [Census Bureau Gazetteer](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html) and population estimates, prebuilt into `places.tsv.gz` (about 0.4 MB, loaded the first time an address box is used) by `tools/build_places.py`; [Photon](https://photon.komoot.io/), with [Nominatim](https://nominatim.org/) as a fallback (OpenStreetMap data), limited to the US; street addresses also from the [US Census Geocoder](https://geocoding.geo.census.gov/) |
| Routing | [OSRM](https://project-osrm.org/) public demo server (OpenStreetMap data) |
| Weather forecasts (next 7 days), alerts, time zones, forecast offices and counties | [NOAA National Weather Service API](https://www.weather.gov/documentation/services-web-api) (raw gridpoint forecasts) |
| Outlooks (days 8–14) | [NOAA Climate Prediction Center](https://www.cpc.ncep.noaa.gov/) 6–10 and 8–14 day temperature and precipitation outlooks, via [NOAA's map services](https://mapservices.weather.noaa.gov/vector/rest/services/outlooks) |
| Past years' weather (trips more than 7 days out) | [NOAA NCEI Global Historical Climatology Network – Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) station records, 2016–2025, precomputed into `climate.bin.gz` (about 0.7 MB) by `tools/build_climate.sh` |
| Wildfires | [NIFC WFIGS current incident locations](https://data-nifc.opendata.arcgis.com/) |
| Work zones | State feeds listed in the [USDOT WZDx feed registry](https://data.transportation.gov/d/69qe-yiui) that need no key |
| Military base gates | Hand-checked list from each base's official pages (linked in the leg), in `gates.json`; base outlines and gate positions from [Overture Maps Foundation](https://overturemaps.org/), which uses OpenStreetMap data (ODbL) |
| Stops & services overlay and planned stops | [Overture Maps Foundation](https://overturemaps.org/) places (CDLA-Permissive-2.0), near major US roads, prebuilt into `stops/` by `tools/build_stops.py` |
| Traffic incidents (optional) | [TomTom Traffic API](https://developer.tomtom.com/) |
| Map tiles | Esri World Street Map, with OpenTopoMap and CARTO as fallbacks |
| Crime overlay | [FBI Crime Data Explorer](https://cde.ucr.cjis.gov/) agency-level Return A files for 2024 and 2025, added up by county with [Census Bureau](https://www.census.gov/programs-surveys/popest.html) population estimates by `tools/build_crime.py`, embedded in the page; older figures from [County Health Rankings](https://www.countyhealthrankings.org/) 2022 (FBI data for 2014 and 2016) where recent reports fall short |
| County boundaries | [us-atlas](https://github.com/topojson/us-atlas) (US Census Bureau cartographic boundaries) |
| Superchargers | [supercharge.info](https://supercharge.info/) (community-maintained) |

## Limitations

- The stops & services places are a snapshot (see `stops/index.json` for the date). Run `tools/build_stops.py` every few months to refresh them. Eateries are limited to a few per square kilometer in busy areas, and truck stops are recognized by category and by chain name, so some independents may show as plain gas stations.
- Military gates are a hand-checked snapshot (see `checked` in `gates.json`), not a live status. Gates close or change hours at any time, so the list needs rechecking every few months. Fort Bragg uses the Canopy Lane gate while the All American gate is closed (since July 2026, for about two years).
- Work zone coverage depends on the state. Many state feeds need a key or block reading from web pages, so for those states the leg links to the state road report instead (a TomTom key fills most of the gap). Construction schedules change often; check again the day you leave.
- Drive times assume normal traffic. Live traffic needs the optional TomTom key.
- Forecast hazards are estimates from model forecasts. Always check official state road reports (linked in each leg) before you set off.
- Weather covers the US only. The National Weather Service forecasts only for the US and its territories, and the station records shipped with the app are US stations. Points outside the US show **No NWS forecast here**.
- Forecasts run 7 days ahead. Further out, the CPC outlooks give only the odds of a warmer, colder, wetter or drier period, not snow or ice, and they stop at about 14 days. RoadSight doesn't show the week 3–4 outlook because NOAA doesn't publish it in a form a web page can read.
- Past years' weather is by week of the year (the 7 days around your date, rounded to the nearest week) at the nearest of about 2,000 NOAA stations, within 75 km (47 mi). Coverage is thinnest in the mountain West and on long rural stretches. Strong wind is recorded only at about 350 larger airport stations. Freezing rain isn't recorded directly, so icing is estimated from temperature and precipitation (plus glaze and ice pellet reports where stations make them). Thunder comes from airport stations only. These describe what was typical. They are not a forecast.
- NWS asks API users to send a descriptive User-Agent header. Web pages can't set that header (the browser sends its own, which NWS accepts), so RoadSight identifies itself only through the browser's.
- Crime figures are county-wide averages of crimes reported to police in 2024 and 2025. They are not a measure of neighborhood safety. Some agencies report late, partly or not at all (much of Florida, New Orleans and Suffolk County, NY, among others), so 393 counties still show a 2014 and 2016 figure, marked as older. A city in several counties counts toward each by population. The FBI publishes a full year once a year, usually in late summer; rerun `tools/build_crime.py` then.
- The free public services used here have fair-use limits and may occasionally be slow or unavailable. If weather can't be loaded, the affected legs are marked **No weather data**, not clear.

## Attribution

Places in the stops & services overlay and planned stops: © Overture Maps Foundation (CDLA-Permissive-2.0).

Military base outlines and gate positions (`gates.json`): © OpenStreetMap contributors, Overture Maps Foundation (ODbL).

Weather forecasts and alerts: NOAA National Weather Service. Outlooks: NOAA Climate Prediction Center. Past weather: NOAA National Centers for Environmental Information, Global Historical Climatology Network – Daily (doi:10.7289/V5D21VHZ), via the NOAA Open Data Dissemination program on AWS. NOAA data is public domain; NOAA does not endorse RoadSight.

## Remaining issues before monetizing

These services have terms that may not allow, or may limit, use in an app with ads or a tip jar. They still need replacing or a closer read:

- **Place search: Photon (komoot) and Nominatim (OpenStreetMap Foundation)** are free public servers with fair-use policies (Nominatim allows at most 1 request per second and no heavy use). The app sends one Photon request at a time per box and uses Nominatim only when Photon fails. The US Census Geocoder is free and has no key; it is asked only about street addresses, after a short pause in typing. A commercial app should use a paid or self-hosted geocoder.
- **Routing: the OSRM public demo server** is meant for demos and light use, not production apps.
- **Map tiles: Esri World Street Map** needs an ArcGIS account for commercial use. OpenTopoMap and CARTO also have usage terms for commercial traffic.
- **TomTom** (optional, the user's own key) has its own free-tier terms.

This project is not affiliated with Tesla, the FBI, NOAA, the National Weather Service or any data provider.
