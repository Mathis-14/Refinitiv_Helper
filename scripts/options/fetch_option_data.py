#!/usr/bin/env python3
"""
Script to fetch option pricing data 

This script demonstrates how to use the option.Definition function to fetch
pricing data for options, including implied volatility and Greeks.
"""

from refinitiv.data.content.ipa.financial_contracts import option


def fetch_option_data(underlying_type, instrument_code, pricing_parameters, fields):
    """
    Fetch pricing data for an option.
    
    Args:
        underlying_type (option.UnderlyingType): Type of underlying asset.
        instrument_code (str): The RIC or identifier for the option.
        pricing_parameters (option.PricingParameters): Parameters for pricing.
        fields (list): List of fields to retrieve.
    
    Returns:
        pandas.DataFrame: DataFrame containing the option data.
    """
    response = option.Definition(
        underlying_type=underlying_type,
        instrument_code=instrument_code,
        pricing_parameters=pricing_parameters,
        fields=fields
    ).get_data()
    
    return response.data.df


def main():
    """
    Main function to demonstrate fetching option data.
    """
    import refinitiv.data as rd
    from datetime import datetime
    
    # Open a session
    rd.open_session()
    
    try:
        # Example: Fetch data for an option
        print("Fetching data for an option...")
        
        pricing_parameters = option.PricingParameters(
            valuation_date=datetime(2022, 1, 12, 0, 0, 0),
            volatility_type="Implied"
        )
        
        fields = [
            "InstrumentCode",
            "ExerciseType",
            "OptionType",
            "ExerciseStyle",
            "EndDate",
            "StrikePrice",
            "MarketValueInDealCcy",
            "VolatilityPercent",
            "DeltaPercent",
            "GammaPercent",
            "ThetaPercent",
            "RhoPercent",
            "ErrorMessage"
        ]
        
        option_df = fetch_option_data(
            option.UnderlyingType.ETI,
            "AAPLA192405000.U",
            pricing_parameters,
            fields
        )
        
        print(option_df)
        
    finally:
        # Close the session
        rd.close_session()


if __name__ == "__main__":
    main()