"""Pull a small ACS Census dataset for one or more counties.

Example:
    Pocahontas County, West Virginia total population from ACS 2024 5-year.

This tutorial stays intentionally small, but it also shows two useful patterns:

1. How to request multiple counties by comma-separating county FIPS codes.
2. How to convert raw Census API field names into friendly field names.
"""

# Keeps type hints readable without requiring Python to evaluate them at runtime.
from __future__ import annotations

# Writes the downloaded Census records to CSV files.
import csv

# Parses the JSON text returned by the Census API into Python lists.
import json

# Reads the optional CENSUS_API_KEY environment variable.
import os

# Builds output file paths relative to this script's folder.
from pathlib import Path

# Converts query parameters into a valid Census API URL query string.
from urllib.parse import urlencode

# Opens the Census API URL and downloads the response.
from urllib.request import urlopen


# Step 1: Choose the Census API endpoint.
# This endpoint means:
# - 2024: ACS data vintage year
# - acs/acs5: American Community Survey 5-year dataset
# The full API guide is here:
# https://www.census.gov/data/developers/guidance/api-user-guide.html
BASE_URL = "https://api.census.gov/data/2024/acs/acs5"


# Step 2: Choose the geography.
# Census APIs use FIPS codes to identify states and counties.
# West Virginia state FIPS = 54.
# Pocahontas County, WV county FIPS = 075.
#
# You can request more than one county by comma-separating county FIPS codes.
# Example: "075,077" pulls Pocahontas County and Preston County.
STATE_FIPS = "54"
COUNTY_FIPS = "075, 077"


# Step 3: Choose the ACS variable or variables.
# B01001 is the "Sex by Age" table.
# B01001_001E is the estimate for total population.
# The E suffix means "estimate." MOE fields use M, such as B01001_001M.
#
# You can request more than one variable by comma-separating variable names.
# Example: "B01001_001E,B19013_001E"
VARIABLES = "B01001_001E, B19013_001E"


# Step 4: Map raw Census API field names to friendly names.
# This does not change what Census returns. It only renames columns after the
# data are downloaded so the CSV is easier for people to read.
FRIENDLY_FIELD_NAMES = {
    "NAME": "geography_name",
    "GEOID": "GEOID",
    "state": "state_fips",
    "county": "county_fips",
    "B01001_001E": "total_population",
    "B19013_001E": "median_household_income",
}


# Step 5: Census API key.
# The Census API requires a key for this request.
# 1. Replace API_GOES_HERE below with your own Census API key, or
# 2. Set an environment variable named CENSUS_API_KEY.
# Do not share API keys or commit real API keys to public repos.
# The placeholder is kept in this script for tutorial simplicity. In real
# development work, store API keys in an environment variable or an external
# local config file that is excluded from version control.
CENSUS_API_KEY = "API_GOES_HERE"


def split_comma_values(value: str) -> list[str]:
    """Turn a comma-separated setting into a clean list of values."""
    return [item.strip() for item in value.split(",") if item.strip()]


def get_api_key() -> str:
    """Read the API key from the environment or the placeholder above."""
    api_key = os.environ.get("CENSUS_API_KEY", "").strip() or CENSUS_API_KEY
    if not api_key or api_key == "API_GOES_HERE":
        raise ValueError(
            "A Census API key is required. Replace API_GOES_HERE in the script "
            "or set the CENSUS_API_KEY environment variable."
        )
    return api_key


def build_api_url() -> str:
    """Build the Census API request URL from simple query parameters."""
    api_key = get_api_key()
    variables = split_comma_values(VARIABLES)

    params = {
        # The get parameter lists the columns we want back from the API.
        # NAME is a friendly geography name supplied by Census.
        # The variables list can contain one or more Census API fields.
        "get": "NAME," + ",".join(variables),
        # The for parameter says which geography type and code we want.
        # Here we want one or more county FIPS codes.
        "for": f"county:{','.join(split_comma_values(COUNTY_FIPS))}",
        # The in parameter nests the county or counties inside West Virginia.
        "in": f"state:{STATE_FIPS}",
        # The key parameter authenticates the request with Census.
        "key": api_key,
    }

    # The Census API expects commas and colons in query values:
    # get=NAME,B01001_001E
    # for=county:075
    # in=state:54
    # safe=",:" keeps those characters readable and API-compatible.
    return f"{BASE_URL}?{urlencode(params, safe=',:')}"


def redact_key(url: str) -> str:
    """Hide the API key before printing the URL to the terminal."""
    key_start = url.find("&key=")
    if key_start == -1:
        return url
    return url[: key_start + len("&key=")] + "<key>"


def fetch_census_data(url: str) -> list[list[str]]:
    """Call the Census API and return the parsed JSON response."""
    with urlopen(url) as response:
        response_text = response.read().decode("utf-8")
    return json.loads(response_text)


def rows_to_dicts(rows: list[list[str]]) -> list[dict[str, str]]:
    """Convert Census API rows into dictionaries keyed by raw API names."""
    header = rows[0]
    records = [dict(zip(header, row)) for row in rows[1:]]
    for record in records:
        # GEOID is the standard Census join field. For county-level data, it is
        # the state FIPS plus county FIPS. Pocahontas County is 54 + 075 = 54075.
        record["GEOID"] = record["state"] + record["county"]
    return records


def records_to_rows(records: list[dict[str, str]], header: list[str]) -> list[list[str]]:
    """Convert record dictionaries back into CSV rows."""
    return [header, *[[record.get(column, "") for column in header] for record in records]]


def make_friendly_rows(records: list[dict[str, str]], header: list[str]) -> list[list[str]]:
    """Rename the header row using FRIENDLY_FIELD_NAMES."""
    friendly_header = [FRIENDLY_FIELD_NAMES.get(column, column) for column in header]
    return [friendly_header, *[[record.get(column, "") for column in header] for record in records]]


def save_to_csv(rows: list[list[str]], output_path: Path) -> None:
    """Save rows to a CSV file."""
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerows(rows)


def print_results(records: list[dict[str, str]]) -> None:
    """Print every returned geography and every requested variable."""
    variables = split_comma_values(VARIABLES)

    print()
    print("Results:")
    for record in records:
        print(f"- {record['NAME']}")
        print(f"  GEOID: {record['GEOID']}")
        print(f"  State FIPS: {record['state']}")
        print(f"  County FIPS: {record['county']}")
        for variable in variables:
            friendly_name = FRIENDLY_FIELD_NAMES.get(variable, variable)
            print(f"  {friendly_name} ({variable}): {record[variable]}")


def main() -> None:
    """Run the tutorial request, print each result, and write CSV files."""
    api_url = build_api_url()

    print("Requesting Census API URL:")
    print(redact_key(api_url))

    # The Census API returns JSON as a list of rows.
    # The first row is the header. Every row after that is a data record.
    rows = fetch_census_data(api_url)
    # Add GEOID to the output after state and county because Census returns
    # state and county separately for this request.
    header = [*rows[0], "GEOID"]
    records = rows_to_dicts(rows)
    raw_rows_with_geoid = records_to_rows(records, header)
    friendly_rows = make_friendly_rows(records, header)

    tutorial_dir = Path(__file__).parent
    raw_output_path = tutorial_dir / "pocahontas_county_population_acs2024.csv"
    friendly_output_path = tutorial_dir / "pocahontas_county_population_acs2024_friendly.csv"

    save_to_csv(raw_rows_with_geoid, raw_output_path)
    save_to_csv(friendly_rows, friendly_output_path)

    print_results(records)

    print()
    print(f"Saved raw CSV: {raw_output_path}")
    print(f"Saved friendly CSV: {friendly_output_path}")


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        print(f"ERROR: {error}")
        raise SystemExit(1)

