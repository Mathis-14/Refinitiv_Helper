#!/usr/bin/env python3
"""
Script to fetch FX data using the Refinitiv Data Library.

This script demonstrates how to use the get_data function to fetch
FX data, including bid, ask, and revenue.
"""

import lseg.data as ld


def fetch_fx_data(universe, fields):
    """
    Fetch FX data for a list of currency pairs.
    
    Args:
        universe (list): List of currency pairs (e.g., ['USD=', 'EUR=']).
        fields (list): List of fields to retrieve.
    
    Returns:
        pandas.DataFrame: DataFrame containing the FX data.
    """
    df = ld.get_data(
        universe=universe,
        fields=fields
    )
    
    return df


def main():
    """
    Main function to demonstrate fetching FX data.
    """
    # Open a session
    ld.open_session()
    
    try:
        # Example: Fetch FX data for USD and EUR
        print("Fetching FX data for USD and EUR...")
        
        universe = ['USD=', 'EUR=']
        fields = ['BID', 'ASK', 'TR.Revenue']
        
        fx_df = fetch_fx_data(universe, fields)
        print(fx_df)
        
    finally:
        # Close the session
        ld.close_session()


if __name__ == "__main__":
    main()