# Census API Tutorial

This tutorial makes one small Census API request and shows how to rename raw Census variables with friendly field names. The current script settings also demonstrate comma-separated inputs for multiple counties and multiple variables:

- Dataset: ACS 2024 5-year
- Geography: Pocahontas County and Preston County, West Virginia
- State FIPS: `54`
- County FIPS: `075,077`
- Variables: `B01001_001E`, `B19013_001E`
- Meaning: total population estimate and median household income estimate

## Run

The Census API requires a key for this request. Either replace `API_GOES_HERE` in `census_api_tutorial.py`, or set an environment variable before running:

```powershell
$env:CENSUS_API_KEY = 'YOUR_KEY_HERE'
```

From this folder:

```powershell
& 'C:\Python Virtual Environments\General\Scripts\python.exe' '.\census_api_tutorial.py'
```

Or from the project root:

```powershell
& 'C:\Python Virtual Environments\General\Scripts\python.exe' '.\tutorial\Census API Tutorial\census_api_tutorial.py'
```

## API URL Pattern

The script builds this endpoint:

```text
https://api.census.gov/data/2024/acs/acs5?get=NAME,B01001_001E,B19013_001E&for=county:075,077&in=state:54
```

The script adds `&key=YOUR_KEY_HERE` when it sends the request.

Important parts:

- `2024/acs/acs5` selects the ACS 2024 5-year dataset.
- `get=NAME,B01001_001E,B19013_001E` asks for the geography name and two data variables.
- `for=county:075,077` asks for Pocahontas County and Preston County.
- `in=state:54` tells the API that the county codes are inside West Virginia.

## Multiple Counties or Variables

In the script, this line controls county FIPS codes:

```python
COUNTY_FIPS = "075, 077"
```

To request only Pocahontas County, use:

```python
COUNTY_FIPS = "075"
```

This line controls requested variables:

```python
VARIABLES = "B01001_001E, B19013_001E"
```

To request only total population, use:

```python
VARIABLES = "B01001_001E"
```

## Friendly Names

The script uses this dictionary to rename raw Census API fields after download:

```python
FRIENDLY_FIELD_NAMES = {
    "NAME": "geography_name",
    "GEOID": "GEOID",
    "state": "state_fips",
    "county": "county_fips",
    "B01001_001E": "total_population",
    "B19013_001E": "median_household_income",
}
```

The raw Census API output keeps fields like `B01001_001E`. The friendly CSV uses names like `total_population`.

The script also creates a `GEOID` field after the API response is downloaded. For county-level data, `GEOID` is the state FIPS plus the county FIPS. Pocahontas County, West Virginia is:

```text
54 + 075 = 54075
```

The script writes two CSVs. Both include `GEOID` so the output can be joined to county geography later:

```text
pocahontas_county_population_acs2024.csv
pocahontas_county_population_acs2024_friendly.csv
```
