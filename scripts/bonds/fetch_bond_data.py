#!/usr/bin/env python3
"""
Script to fetch bond pricing data

This script demonstrates how to use the bond.Definition function to fetch
pricing data for bonds, including instrument description, market data date,
price, yield, and spreads.
"""

from lseg.data.content.ipa.financial_contracts import bond


def fetch_single_bond_data(instrument_code, fields):
    """
    Fetch pricing data for a single bond.
    
    Args:
        instrument_code (str): The RIC or identifier for the bond.
        fields (list): List of fields to retrieve.
    
    Returns:
        pandas.DataFrame: DataFrame containing the bond data.
    """
    response = bond.Definition(
        instrument_code=instrument_code,
        fields=fields
    ).get_data()
    
    return response.data.df


def fetch_multiple_bonds_data(universe, fields):
    """
    Fetch pricing data for multiple bonds.
    
    Args:
        universe (list): List of bond definitions.
        fields (list): List of fields to retrieve.
    
    Returns:
        pandas.DataFrame: DataFrame containing the bond data.
    """
    from refinitiv.data.content.ipa.financial_contracts import rdf
    
    response = rdf.Definitions(
        universe=universe,
        fields=fields
    ).get_data()
    
    return response.data.df


def main():
    """
    Main function to demonstrate fetching bond data.
    """
    import lseg.data as rd
    
    # Open a session
    rd.open_session()
    
    try:
        # Example 1: Fetch data for a single bond
        print("Fetching data for a single bond...")
        single_bond_fields = [
            "InstrumentDescription",
            "MarketDataDate",
            "Price",
            "YieldPercent",
            "GovernmentSpreadBp",
            "SectorRatingSpreadBp"
        ]
        single_bond_df = fetch_single_bond_data("US5YT=RR", single_bond_fields)
        print(single_bond_df)
        
        # Example 2: Fetch data for multiple bonds
        print("\nFetching data for multiple bonds...")
        from refinitiv.data.content.ipa.financial_contracts import bond as bond_module
        
        universe = [
            bond_module.Definition(instrument_code="US1YT=RR"),
            bond_module.Definition(instrument_code="US5YT=RR"),
            bond_module.Definition(instrument_code="US10YT=RR")
        ]
        
        multiple_bonds_fields = [
            "InstrumentDescription",
            "MarketDataDate",
            "Price",
            "YieldPercent",
            "ZSpreadBp"
        ]
        
        multiple_bonds_df = fetch_multiple_bonds_data(universe, multiple_bonds_fields)
        print(multiple_bonds_df)
        
    finally:
        # Close the session
        rd.close_session()


if __name__ == "__main__":
    main()