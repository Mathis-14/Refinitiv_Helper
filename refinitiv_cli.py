#!/usr/bin/env python3
"""
Refinitiv CLI Tool - Enhanced Version

A comprehensive command-line interface for financial instrument discovery and data import.
Supports bond discovery by country, advanced filtering, and smart data export.
"""

import argparse
import sys
import os
import lseg.data as rd
from datetime import datetime, timedelta
from lseg.data.content.ipa.financial_contracts import bond, eti_option
from lseg.data.content import search

# Ensure data directory exists
os.makedirs('data/output', exist_ok=True)

# Country to bond patterns mapping
COUNTRY_BOND_PATTERNS = {
    'US': {
        'name': 'United States',
        'currency': 'USD',
        'patterns': {
            'government': ['US1YT=RR', 'US2YT=RR', 'US5YT=RR', 'US10YT=RR', 'US30YT=RR'],
            'tips': ['USTI5Y=RR', 'USTI10Y=RR'],
            'agencies': ['FNA', 'FNMA', 'FHLB']  # Base patterns, need RIC completion
        }
    },
    'FR': {
        'name': 'France',
        'currency': 'EUR',
        'patterns': {
            'government': ['FR5YT=RR', 'FR10YT=RR', 'FR30YT=RR'],
            'btans': ['FR2YT=RR', 'FR3YT=RR', 'FR5YT=RR'],
            'btfs': ['FR1YT=RR']
        }
    },
    'DE': {
        'name': 'Germany',
        'currency': 'EUR',
        'patterns': {
            'government': ['DE2YT=RR', 'DE5YT=RR', 'DE10YT=RR', 'DE30YT=RR']
        }
    },
    'GB': {
        'name': 'United Kingdom',
        'currency': 'GBP',
        'patterns': {
            'government': ['GB2YT=RR', 'GB5YT=RR', 'GB10YT=RR', 'GB30YT=RR']
        }
    },
    'JP': {
        'name': 'Japan',
        'currency': 'JPY',
        'patterns': {
            'government': ['JP2YT=RR', 'JP5YT=RR', 'JP10YT=RR', 'JP20YT=RR']
        }
    }
}


def open_session():
    """Open a session with the Refinitiv Data Library."""
    try:
        rd.open_session()
        print("Session opened successfully.")
    except Exception as e:
        print(f"Error opening session: {e}")
        sys.exit(1)


def discover_bonds_by_country(country_code, bond_type=None):
    """
    Discover bonds for a specific country.
    
    Args:
        country_code (str): 2-letter country code (US, FR, DE, etc.)
        bond_type (str): Type of bonds to filter (government, tips, etc.)
        
    Returns:
        list: List of bond RICs for the specified country and type
    """
    country_code = country_code.upper()
    
    if country_code not in COUNTRY_BOND_PATTERNS:
        available_countries = list(COUNTRY_BOND_PATTERNS.keys())
        raise ValueError(f"Country '{country_code}' not supported. Available: {', '.join(available_countries)}")
    
    country_data = COUNTRY_BOND_PATTERNS[country_code]
    
    if bond_type:
        bond_type = bond_type.lower()
        if bond_type not in country_data['patterns']:
            available_types = list(country_data['patterns'].keys())
            raise ValueError(f"Bond type '{bond_type}' not available for {country_data['name']}. Available: {', '.join(available_types)}")
        return country_data['patterns'][bond_type]
    
    # Return all bond types if no specific type requested
    all_bonds = []
    for bond_category in country_data['patterns'].values():
        all_bonds.extend(bond_category)
    return all_bonds


def discover_and_export_bonds(args):
    """
    Discover bonds by country and export results.
    
    Args:
        args: Parsed command line arguments
    """
    try:
        # Discover bonds for the specified country
        bonds = discover_bonds_by_country(args.country, args.type)
        
        print(f"🔍 Discovering bonds for {args.country.upper()}")
        print(f"Found {len(bonds)} bonds")
        
        if args.top:
            bonds = bonds[:args.top]
            print(f"Limited to top {args.top} bonds")
        
        # Fetch data for discovered bonds
        df = fetch_multiple_bonds_data(bonds)
        
        if df is not None and not df.empty:
            print(f"\n📊 Bond Data:")
            print(df)
            
            # Export if requested
            if args.export:
                if args.export == 'auto':
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    export_file = f'data/output/bonds_{args.country}_{timestamp}.csv'
                else:
                    export_file = args.export
                
                df.to_csv(export_file, index=False)
                print(f"\n✅ Data exported to {export_file}")
        else:
            print("No bond data available")
            
    except Exception as e:
        print(f"❌ Error discovering bonds: {e}")


def fetch_multiple_bonds_data(bond_codes):
    """
    Fetch pricing data for multiple bonds.
    
    Args:
        bond_codes (list): List of bond RICs
        
    Returns:
        DataFrame: Combined data for all bonds
    """
    if not bond_codes:
        return None
    
    try:
        # Fetch data for each bond individually and combine
        # Note: rdf.Definitions is not available in current API version
        results = []
        
        for bond_code in bond_codes:
            try:
                response = bond.Definition(
                    instrument_code=bond_code,
                    fields=[
                        "InstrumentDescription",
                        "MarketDataDate",
                        "Price",
                        "YieldPercent",
                        "GovernmentSpreadBp",
                        "SectorRatingSpreadBp",
                        "MaturityDate",
                        "CouponRate",
                        "Currency"
                    ]
                ).get_data()
                
                if response and hasattr(response, 'data') and hasattr(response.data, 'df'):
                    df = response.data.df
                    # Add bond code to identify each bond
                    df['InstrumentCode'] = bond_code
                    results.append(df)
                    
            except Exception as e:
                print(f"Warning: Could not fetch data for {bond_code}: {e}")
                continue
        
        if results:
            import pandas as pd
            return pd.concat(results, ignore_index=True)
        else:
            return None
        
    except Exception as e:
        print(f"Error fetching multiple bonds data: {e}")
        return None


def close_session():
    """Close the session with the Refinitiv Data Library."""
    try:
        rd.close_session()
        print("Session closed successfully.")
    except Exception as e:
        print(f"Error closing session: {e}")


def fetch_bond_data(instrument_code, export_file=None):
    """Fetch bond pricing data."""
    try:
        response = bond.Definition(
            instrument_code=instrument_code,
            fields=[
                "InstrumentDescription",
                "MarketDataDate",
                "Price",
                "YieldPercent",
                "GovernmentSpreadBp",
                "SectorRatingSpreadBp"
            ]
        ).get_data()
        
        df = response.data.df
        print(df)
        
        if export_file:
            # Generate unique filename with timestamp if no specific name provided
            if export_file == 'auto':
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                export_file = f'data/output/bond_{instrument_code.replace("=", "").replace("/", "_")}_{timestamp}.csv'
            df.to_csv(export_file, index=False)
            print(f"Data exported to {export_file}")
            
    except Exception as e:
        print(f"Error fetching bond data: {e}")


def fetch_option_data(instrument_code, export_file=None):
    """Fetch option pricing data."""
    try:
        pricing_parameters = eti_option.PricingParameters(
            valuation_date=datetime(2022, 1, 12, 0, 0, 0),
            volatility_type="Implied"
        )
        
        response = eti_option.Definition(
            underlying_type=eti_option.UnderlyingType.ETI,
            instrument_code=instrument_code,
            pricing_parameters=pricing_parameters,
            fields=[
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
        ).get_data()
        
        df = response.data.df
        print(df)
        
        if export_file:
            # Generate unique filename with timestamp if no specific name provided
            if export_file == 'auto':
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                export_file = f'data/output/option_{instrument_code.replace("=", "").replace("/", "_").replace(".", "_")}_{timestamp}.csv'
            df.to_csv(export_file, index=False)
            print(f"Data exported to {export_file}")
            
    except Exception as e:
        print(f"Error fetching option data: {e}")


def fetch_fx_data(universe, export_file=None):
    """Fetch FX data."""
    try:
        df = rd.get_data(
            universe=universe,
            fields=['BID', 'ASK', 'TR.Revenue']
        )
        
        print(df)
        
        if export_file:
            # Generate unique filename with timestamp if no specific name provided
            if export_file == 'auto':
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                currency_pairs = '_'.join([pair.replace('=', '') for pair in universe])
                export_file = f'data/output/fx_{currency_pairs}_{timestamp}.csv'
            df.to_csv(export_file, index=False)
            print(f"Data exported to {export_file}")
            
    except Exception as e:
        print(f"Error fetching FX data: {e}")


def fetch_equity_data(universe, export_file=None):
    """Fetch equity data."""
    try:
        df = rd.get_data(
            universe=universe,
            fields=['TR.Revenue', 'TR.GrossProfit']
        )
        
        print(df)
        
        if export_file:
            # Generate unique filename with timestamp if no specific name provided
            if export_file == 'auto':
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                tickers = '_'.join([ticker.replace('.', '_') for ticker in universe])
                export_file = f'data/output/equity_{tickers}_{timestamp}.csv'
            df.to_csv(export_file, index=False)
            print(f"Data exported to {export_file}")
            
    except Exception as e:
        print(f"Error fetching equity data: {e}")


def fetch_news_headlines(query, export_file=None):
    """Fetch news headlines."""
    try:
        dNow = datetime.now().date()
        maxenddate = dNow - timedelta(days=7)
        
        headlines = rd.news.get_headlines(
            query=query,
            start=str(dNow),
            end=str(maxenddate),
            count=10
        )
        
        print(headlines)
        
        if export_file:
            # Generate unique filename with timestamp if no specific name provided
            if export_file == 'auto':
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                # Create a safe filename from the query
                query_safe = query.replace(' ', '_').replace(':', '').replace('AND', '').replace('OR', '')[:50]
                export_file = f'data/output/news_{query_safe}_{timestamp}.csv'
            headlines.to_csv(export_file, index=False)
            print(f"Data exported to {export_file}")
            
    except Exception as e:
        print(f"Error fetching news headlines: {e}")


def main():
    """Main function to parse command-line arguments and execute commands."""
    parser = argparse.ArgumentParser(description='Refinitiv CLI Tool - Enhanced Financial Data Discovery')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Instruments command (NEW - Discovery feature)
    instruments_parser = subparsers.add_parser('instruments', help='Discover financial instruments')
    instruments_subparsers = instruments_parser.add_subparsers(dest='asset_class', help='Asset classes')
    
    # Bonds subcommand
    bonds_parser = instruments_subparsers.add_parser('bonds', help='Discover and import bonds')
    bonds_parser.add_argument('country', type=str, help='Country code (US, FR, DE, GB, JP)')
    bonds_parser.add_argument('--type', type=str, default=None, help='Bond type (government, corporate, tips, etc.)')
    bonds_parser.add_argument('--top', type=int, default=None, help='Limit to top N results')
    bonds_parser.add_argument('--export', type=str, default=None, help='Export to CSV (use "auto" for automatic naming)')
    
    # Existing commands (maintained for backward compatibility)
    bond_parser = subparsers.add_parser('bond', help='Fetch data for a specific bond')
    bond_parser.add_argument('instrument_code', type=str, help='Instrument code for the bond')
    bond_parser.add_argument('--export', type=str, default=None, help='Export data to CSV file (use "auto" for automatic filename with timestamp)')
    
    # Option command
    option_parser = subparsers.add_parser('option', help='Fetch option data')
    option_parser.add_argument('instrument_code', type=str, help='Instrument code for the option')
    option_parser.add_argument('--export', type=str, default=None, help='Export data to CSV file (use "auto" for automatic filename with timestamp)')
    
    # FX command
    fx_parser = subparsers.add_parser('fx', help='Fetch FX data')
    fx_parser.add_argument('universe', type=str, nargs='+', help='List of currency pairs')
    fx_parser.add_argument('--export', type=str, default=None, help='Export data to CSV file (use "auto" for automatic filename with timestamp)')
    
    # Equity command
    equity_parser = subparsers.add_parser('equity', help='Fetch equity data')
    equity_parser.add_argument('universe', type=str, nargs='+', help='List of stock identifiers')
    equity_parser.add_argument('--export', type=str, default=None, help='Export data to CSV file (use "auto" for automatic filename with timestamp)')
    
    # News command
    news_parser = subparsers.add_parser('news', help='Fetch news data')
    news_parser.add_argument('query', type=str, help='News search query')
    news_parser.add_argument('--export', type=str, default=None, help='Export data to CSV file (use "auto" for automatic filename with timestamp)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    open_session()
    
    try:
        # NEW: Handle instruments discovery
        if args.command == 'instruments':
            if hasattr(args, 'asset_class') and args.asset_class == 'bonds':
                discover_and_export_bonds(args)
            else:
                print("Asset class not specified or not supported.")
                print("Available: bonds (more coming soon)")
        # EXISTING: Handle individual instrument data fetching
        elif args.command == 'bond':
            fetch_bond_data(args.instrument_code, args.export)
        elif args.command == 'option':
            fetch_option_data(args.instrument_code, args.export)
        elif args.command == 'fx':
            fetch_fx_data(args.universe, args.export)
        elif args.command == 'equity':
            fetch_equity_data(args.universe, args.export)
        elif args.command == 'news':
            fetch_news_headlines(args.query, args.export)
    
    finally:
        close_session()


if __name__ == '__main__':
    main()