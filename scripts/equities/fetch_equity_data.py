#!/usr/bin/env python3
"""
Script to fetch equity data 

This script demonstrates how to use the get_data function to fetch
equity data, including revenue and gross profit.
"""

import lseg.data as ld


def fetch_equity_data(universe, fields):
    """
    Fetch equity data for a list of stocks.
    
    Args:
        universe (list): List of stock identifiers (e.g., ['AAPL.O', 'MSFT.O']).
        fields (list): List of fields to retrieve.
    
    Returns:
        pandas.DataFrame: DataFrame containing the equity data.
    """
    df = ld.get_data(
        universe=universe,
        fields=fields
    )
    
    return df


def main():
    """
    Main function to demonstrate fetching equity data.
    """
    # Open a session
    ld.open_session()
    
    try:
        # Example: Fetch equity data for AAPL and MSFT
        print("Fetching equity data for AAPL and MSFT...")
        
        universe = ['AAPL.O', 'MSFT.O']
        fields = ['TR.Revenue', 'TR.GrossProfit']
        
        equity_df = fetch_equity_data(universe, fields)
        print(equity_df)
        
    finally:
        # Close the session
        ld.close_session()


if __name__ == "__main__":
    main()