# RoadSight

See the weather, hazards and alerts ahead on every leg of your drive.

RoadSight is a road trip risk and hazard checker that runs entirely in your browser. Add an origin, any stops, and a destination; set when each leg starts (or let it continue on arrival from the last leg); and get the forecast and road hazards for the times you'll actually be driving each stretch.

## Features

- **Route planner:** answer a few questions (origin, destination, leave and arrive-by dates, least and most driving per day, number of stops, electric vehicle and range). Optionally avoid significant weather, driving in darkness or high-crime areas. The planner:
  - fills in anything left blank and explains anything that makes the trip impossible
  - compares the routes it finds and labels the fastest, shortest and safest; pick any route from the list (or tap a label) to see the plan for it
  - splits the drive into days and places overnight, charging (Tesla Supercharger) and break stops. Breaks and overnight stops are always in a real town, city or highway service area (from OpenStreetMap), never at a random point on the road; if a long stretch has no town, the plan says so
  - for an electric vehicle, plans each charging hop to arrive with about 20% range left, and prefers chargers where another one further on is still reachable on the same charge, in case the first is out of service. Each charging stop lists its backup, and the plan warns about any charger without one
  - sets departure times, moving them when the forecast shows bad weather, and lists the legs that need attention
- **Share links:** **Share trip** creates a link holding the whole trip (stops, times and route choices), so it opens on any device without an account.
- **Itinerary:** origin, stops and destination with search, reordering and time zones. Legs can be collapsed to a one-glance summary. Each leg either departs at a set time or continues on arrival after an optional stop.
- **Weather along each leg:** hourly forecasts at about a dozen points, timed to when you'll pass them (up to about 16 days ahead).
- **Historical averages for trips further out:** past the forecast range, each leg shows how often snow, rain, ice and wind occurred on the same dates (±3 days) over the past 10 years, including the chance of meeting snow anywhere along the leg. It is clearly labeled as informational only, because actual conditions may differ.
- **Road conditions by road:** each highway on the leg, with forecast hazards such as snow, ice, fog, wind, storms and heat. With a free TomTom key, reported closures, crashes and roadworks are added.
- **Advice panel:** a recommendation for each leg (go, delay, leave earlier, take another route or postpone), hazard-specific driving tips, breaks and a pre-trip checklist.
- **Safer options:** alternate routes and departure times that avoid hazardous stretches, with one-click switching.
- **Official alerts:** active US National Weather Service warnings along the route.
- **Severe weather alert overlay (toggle):** areas under Severe or Extreme National Weather Service alerts, drawn on the map. If a leg passes through one while it's in effect, the overlay turns on by itself and the leg shows a red warning with the alert, when you're in the area and how long it lasts.
- **Construction and closures:** road closures, lane closures, detours and work zones on your route during your travel window, in driving order, with dates, reduced speed limits and whether workers are present. Data comes from state work zone feeds (WZDx) and, with a TomTom key, TomTom roadworks. Work zones going the other way or on crossing roads are left out. A full closure when you pass marks the leg. Traffic cones mark work zones on the map, and closures pulse.
- **Wildfires near the route:** current fires within 25 miles, with size, containment and distance, from the National Interagency Fire Center. They are also marked on the map.
- **Official sources:** the agencies covering each leg, emergency services first. That means each county's sheriff, fire and emergency management, then state patrol and road reports, then National Weather Service forecast offices, with links to their pages and social accounts.
- **Map overlays:**
  - Severe weather alert areas (toggle).
  - Day markers on multi-day trips ("Day 1", "Day 2"…) where each day's driving starts; click one to zoom to that day.
  - Animated weather on the road (rain, snow, sleet, ice, fog, wind, lightning and heat haze).
  - Reported incidents.
  - Suggested alternate routes.
  - County violent crime overlay (toggle).
  - Tesla Superchargers near the route (toggle).

## Using it

Open `index.html` in any modern browser. There's nothing to install and no account is needed. Your trip and settings are saved in your browser.

Optional: add a free [TomTom API key](https://developer.tomtom.com/) under **Traffic data** for live incidents and closures. The key is stored only in your browser.

## Data sources

| What | Source |
| --- | --- |
| Place search | [Open-Meteo Geocoding](https://open-meteo.com/), [Photon](https://photon.komoot.io/) and [Nominatim](https://nominatim.org/) (OpenStreetMap data) |
| Routing | [OSRM](https://project-osrm.org/) public demo server (OpenStreetMap data) |
| Weather forecasts | [Open-Meteo](https://open-meteo.com/) |
| Historical weather (trips beyond the forecast range) | [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) (ERA5 reanalysis) |
| Weather alerts, forecast offices and counties | [US National Weather Service API](https://www.weather.gov/documentation/services-web-api) |
| Wildfires | [NIFC WFIGS current incident locations](https://data-nifc.opendata.arcgis.com/) |
| Work zones | State feeds listed in the [USDOT WZDx feed registry](https://data.transportation.gov/d/69qe-yiui) that need no key |
| Towns and service areas for planned stops | [OpenStreetMap](https://www.openstreetmap.org/) via the [Overpass API](https://overpass-api.de/) |
| Traffic incidents (optional) | [TomTom Traffic API](https://developer.tomtom.com/) |
| Map tiles | Esri World Street Map, with OpenTopoMap and CARTO as fallbacks |
| Crime overlay | [County Health Rankings](https://www.countyhealthrankings.org/) 2022 release: FBI Uniform Crime Reporting violent crime per 100,000 residents (2014 and 2016 average), embedded in the page |
| County boundaries | [us-atlas](https://github.com/topojson/us-atlas) (US Census Bureau cartographic boundaries) |
| Superchargers | [supercharge.info](https://supercharge.info/) (community-maintained) |

## Limitations

- Work zone coverage depends on the state. Many state feeds need a key or block reading from web pages, so for those states the leg links to the state road report instead (a TomTom key fills most of the gap). Construction schedules change often; check again the day you leave.
- Drive times assume normal traffic. Live traffic needs the optional TomTom key.
- Forecast hazards are estimates from model forecasts. Always check official state road reports (linked in each leg) before you set off.
- Historical averages describe what was typical in past years. They are not a forecast and may not match the conditions on your trip.
- Crime figures are county-wide averages from older FBI data. They are not a measure of neighborhood safety.
- The free public services used here have fair-use limits and may occasionally be slow or unavailable. If weather can't be loaded (for example, the weather service's daily limit was reached), the affected legs are marked **No weather data**, not clear.

This project is not affiliated with Tesla, the FBI, the National Weather Service or any data provider.
