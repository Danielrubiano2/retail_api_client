import argparse
import json
import sys

import requests


DEFAULT_SERVER = "http://localhost:5000"


def get_data(server, resource, item_id=None, filters=None):
    """Send a GET request to the retail API."""

    url = f"{server}/api/{resource}"

    if item_id is not None:
        url = f"{url}/{item_id}"

    try:
        response = requests.get(
            url,
            params=filters,
            timeout=5
        )

        response.raise_for_status()

    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API server.")
        print(f"Make sure the server is running at {server}")
        sys.exit(1)

    except requests.exceptions.Timeout:
        print("Error: The API request timed out.")
        sys.exit(1)

    except requests.exceptions.HTTPError as error:
        print(f"API error: {error}")

        try:
            print(json.dumps(response.json(), indent=2))
        except ValueError:
            print(response.text)

        sys.exit(1)

    return response.json()


def parse_filters(filter_arguments):
    """Convert KEY=VALUE arguments into a dictionary."""

    filters = {}

    for filter_argument in filter_arguments:

        if "=" not in filter_argument:
            raise ValueError(
                f"Invalid filter '{filter_argument}'. "
                "Use the format KEY=VALUE."
            )

        key, value = filter_argument.split("=", 1)

        if not key:
            raise ValueError(
                "Filter key cannot be empty."
            )

        filters[key] = value

    return filters


def main():
    parser = argparse.ArgumentParser(
        description="Command-line client for the Retail API"
    )

    parser.add_argument(
        "resource",
        choices=[
            "products",
            "customers",
            "orders",
            "stores",
            "inventory",
            "employees",
            "suppliers",
            "categories",
            "promotions",
            "shipments",
            "returns"
        ],
        help="The type of retail data to retrieve"
    )

    parser.add_argument(
        "--id",
        type=int,
        help="Retrieve a specific record by ID"
    )

    parser.add_argument(
        "--filter",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Filter results. Can be used multiple times."
    )

    parser.add_argument(
        "--server",
        default=DEFAULT_SERVER,
        help=f"API server URL (default: {DEFAULT_SERVER})"
    )

    args = parser.parse_args()

    try:
        filters = parse_filters(args.filter)

    except ValueError as error:
        parser.error(str(error))

    result = get_data(
        server=args.server,
        resource=args.resource,
        item_id=args.id,
        filters=filters
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
