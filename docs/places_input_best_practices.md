# Places API Input Optimization

## 1. Objective
How I will test input variants (to find the best venue‑recommendation config).

## 2. Input flow and Variants

| Input Mode                    | Handling                                                                                                   |
|-------------------------------|------------------------------------------------------------------------------------------------------------|
| **City**                      | “New York City, NY” → geocode → single lat/lng                                                              |
| **Borough**                   | “Manhattan” → geocode → single lat/lng                                                                     |
| **Neighborhood (multi‑select)** | e.g. [“Hell’s Kitchen”, “Chelsea”] → geocode each → union results                                         |
| **ZIP Code**                  | “10001” → geocode → single lat/lng                                                                          |
| **Radius + Text**             | “Manhattan + 3 mile radius” → parse out text & radius → geocode text → lat/lng + radius                    |
| **Direct Coordinates**        | User supplies lat/lng → bypass geocode                                                                      |

 **Total scenarios**: 6 input × 5 radii = **30**

---

## 3. Metrics 

### 3.1 How good are the results?
- **Result Count** (Total venues returned, do we have options?) 
- **Zero‑Hit Rate**  (% of queries with no results, high zero rate is not good; so we never show an empty map)
- **Avg Distance** (from center and see how relevant the returned venues are)  
- **Distance Spread** (min/max)  
- **Average Rating** (Quality check, mean user rating)
- **Category Diversity** (# of unique types)    

### 3.2 Performance & Reliability
- **Geocode Latency** (text to lat/long)
- **Places API Latency**  (API response time)
- **Error Rate** (Frequency of API errors)  
- **Geocode Success Rate** ( How successful is the API converting the address) 

### 3.3 Geographic Coverage and Redundancy
- **% Within Radius**  (Making sure we use the user's circle)
- **Duplicates** (same place returned multiple times)  

---

## 4. Methodology

1. **Script**  
   - Loop through each of the 30 scenarios  
   - Call `/geocode` → Places API → save JSON under `data/results/…`  
2. **Notebook Analysis**  
   - Load JSONs into pandas  
   - Compute above metrics per scenario  
   - Generate bar charts (result counts, latencies) and scatter plots (distance vs count)  

---

## 5. Things to Consider / API Filters

- **Supported NearbySearch filters**  
  - `type` (e.g. `restaurant`, `establishment`; if we want more precisely we can use the type and specify the word with keyword="event" to approximate.)  
  - `keyword` (free‑text search in name/address)  
  - `minprice` / `maxprice` (0–4 tiers)  
  - `opennow` (TRUE = only open venues now; Useful for last minute events)  
  - `rankby` (`prominence` or `distance`; note that `radius` is ignored with `distance`)

- **Fields requiring a Details call**  
  - `formatted_phone_number`, `website`, full `photos` → batch‑fetch via `/place/details`

- **Unsupported filters**
  - No capacity or indoor/outdoor filters; use `keyword="indoor"`  
  - Multi‑select neighborhoods, multi‑select → multiple geocode calls + union. Treat each area independently

---

## 6. Next Steps
- Run test code across 30 scenarios
- Come up with preliminary metrics & visualizations