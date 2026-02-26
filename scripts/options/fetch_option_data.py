#!/usr/bin/env python3
import lseg.data as rd
import pandas as pd
from pathlib import Path
from lseg.data.content.ipa.financial_contracts import eti_option as option

def fetch_option_data(instrument_code: str, fields: list):
    """
    Fetch current pricing data for an exchange-traded option.
    """
    pricing_parameters = option.PricingParameters(
        volatility_type="Implied"
    )
    
    response = option.Definition(
        instrument_code=instrument_code,
        pricing_parameters=pricing_parameters,
        fields=fields
    ).get_data()
    
    return response.data.df

def main():
    # Open LSEG session
    rd.open_session()
    
    try:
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
        
        # Fetch the data
        instrument = "LVMH1W5300aC6.EX"
        option_df = fetch_option_data(
            instrument_code=instrument,
            fields=fields
        )
        
        # Configure Pandas display options for terminal output
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', 1000)
        
        print(f"--- Option Pricing Data for {instrument} ---")
        print(option_df.to_string(index=False))
        
        # Resolve script directory and define output path
        script_dir = Path(__file__).resolve().parent
        output_filepath = script_dir / "option_pricing_data.csv"
        
        # Save to CSV
        option_df.to_csv(output_filepath, index=False)
        print(f"\nData successfully saved to: {output_filepath}")
        
    finally:
        rd.close_session()

if __name__ == "__main__":
    main()