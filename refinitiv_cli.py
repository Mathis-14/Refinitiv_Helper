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
            # Format data for display
            formatted_df = format_bond_data_for_display(df)
            print(f"\n📊 Bond Data:")
            print(formatted_df.to_string(index=False))
            
            # Export if requested
            if args.export:
                if args.export == 'auto':
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    export_file = f'data/output/bonds_{args.country}_{timestamp}.csv'
                else:
                    export_file = args.export
                
                # Export the original (unformatted) DataFrame for CSV
                df.to_csv(export_file, index=False)
                print(f"\n✅ Data exported to {export_file}")
        else:
            print("No bond data available")
            
    except Exception as e:
        print(f"❌ Error discovering bonds: {e}")


def fetch_multiple_bonds_data(bond_codes):
    """
    Fetch and properly parse pricing data for multiple bonds.
    
    Args:
        bond_codes (list): List of bond RICs
        
    Returns:
        DataFrame: Combined data for all bonds with parsed fields
    """
    if not bond_codes:
        return None
    
    try:
        results = []
        skipped_bonds = []
        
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
                    
                    # Parse and reorganize data
                    if not df.empty and 'InstrumentDescription' in df.columns:
                        parsed_data = []
                        for idx, row in df.iterrows():
                            description = row['InstrumentDescription']
                            parsed = parse_bond_description(description, bond_code)
                            
                            # Create organized row
                            organized_row = {
                                'InstrumentCode': bond_code,
                                'Issuer': parsed['issuer'],
                                'CouponRate': parsed['coupon_rate'],
                                'MaturityDate': parsed['maturity_date'],
                                'Currency': parsed['currency'],
                                'Price': row.get('Price', None),
                                'YieldPercent': row.get('YieldPercent', None),
                                'GovernmentSpreadBp': row.get('GovernmentSpreadBp', None),
                                'SectorRatingSpreadBp': row.get('SectorRatingSpreadBp', None),
                                'MarketDataDate': row.get('MarketDataDate', None),
                                'InstrumentDescription': description  # Keep original
                            }
                            parsed_data.append(organized_row)
                        
                        # Create new DataFrame with proper structure
                        import pandas as pd
                        organized_df = pd.DataFrame(parsed_data)
                        
                        # Convert dates to datetime
                        if 'MaturityDate' in organized_df.columns:
                            organized_df['MaturityDate'] = pd.to_datetime(organized_df['MaturityDate'])
                        if 'MarketDataDate' in organized_df.columns:
                            organized_df['MarketDataDate'] = pd.to_datetime(organized_df['MarketDataDate'])
                            
                        # Reorder columns logically
                        column_order = [
                            'InstrumentCode', 'Issuer', 'Currency',
                            'CouponRate', 'MaturityDate', 'Price',
                            'YieldPercent', 'GovernmentSpreadBp',
                            'SectorRatingSpreadBp', 'MarketDataDate',
                            'InstrumentDescription'
                        ]
                        
                        # Only include columns that exist
                        final_columns = [col for col in column_order if col in organized_df.columns]
                        organized_df = organized_df[final_columns]
                        
                        results.append(organized_df)
                    else:
                        print(f"Warning: Empty or invalid data received for {bond_code}")
                        skipped_bonds.append(bond_code)
                else:
                    print(f"Warning: No valid data in response for {bond_code}")
                    skipped_bonds.append(bond_code)
                    
            except Exception as e:
                print(f"Warning: Could not fetch data for {bond_code}: {e}")
                skipped_bonds.append(bond_code)
                continue
        
        if results:
            final_df = pd.concat(results, ignore_index=True)
            
            # Inform user about skipped bonds if any
            if skipped_bonds:
                print(f"⚠️  Skipped {len(skipped_bonds)} bonds due to errors: {', '.join(skipped_bonds)}")
                
            return final_df
        else:
            print("❌ No valid bond data could be retrieved")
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


def parse_bond_description(description, instrument_code):
    """
    Parse bond description string into components.
    
    Args:
        description (str): Bond description string (e.g., "JPGV   1.300 02/01/28")
        instrument_code (str): Bond RIC code (e.g., "JP2YT=RR")
        
    Returns:
        dict: Parsed bond components
    """
    try:
        # Extract currency from instrument code (first 2 chars)
        currency = instrument_code[:2] if instrument_code else ''
        
        # Parse description components
        parts = description.split()
        issuer = parts[0] if len(parts) > 0 else ''
        coupon = parts[1] if len(parts) > 1 else '0'
        maturity_str = parts[2] if len(parts) > 2 else ''
        
        # Convert coupon to float
        try:
            coupon_rate = float(coupon)
        except ValueError:
            coupon_rate = 0.0
            
        # Parse maturity date (multiple formats)
        maturity_date = None
        if maturity_str:
            try:
                # Try DD/MM/YY format first
                maturity_date = datetime.strptime(maturity_str, '%d/%m/%y')
            except ValueError:
                try:
                    # Try MM/DD/YY format
                    maturity_date = datetime.strptime(maturity_str, '%m/%d/%y')
                except ValueError:
                    try:
                        # Try YYYY-MM-DD format
                        maturity_date = datetime.strptime(maturity_str, '%Y-%m-%d')
                    except ValueError:
                        maturity_date = None
                        
        return {
            'issuer': issuer,
            'coupon_rate': coupon_rate,
            'maturity_date': maturity_date,
            'currency': currency
        }
        
    except Exception as e:
        print(f"Warning: Could not parse bond description '{description}': {e}")
        return {
            'issuer': '',
            'coupon_rate': 0.0,
            'maturity_date': None,
            'currency': instrument_code[:2] if instrument_code else ''
        }


def format_bond_data_for_display(df):
    """Format bond data for better terminal display."""
    if df.empty:
        return df
        
    # Import pandas locally to avoid circular import issues
    import pandas as pd
    
    # Create display copy
    display_df = df.copy()
    
    # Format numeric columns
    if 'Price' in display_df.columns:
        display_df['Price'] = display_df['Price'].apply(lambda x: f"{x:.3f}" if pd.notna(x) and x != '' else "")
    if 'YieldPercent' in display_df.columns:
        display_df['YieldPercent'] = display_df['YieldPercent'].apply(lambda x: f"{x:.3f}%" if pd.notna(x) and x != '' else "")
    if 'CouponRate' in display_df.columns:
        display_df['CouponRate'] = display_df['CouponRate'].apply(lambda x: f"{x:.3f}%" if pd.notna(x) and x != '' else "")
    if 'GovernmentSpreadBp' in display_df.columns:
        display_df['GovernmentSpreadBp'] = display_df['GovernmentSpreadBp'].apply(lambda x: f"{x:.1f}" if pd.notna(x) and x != '' and str(x) != '0' else "")
    if 'SectorRatingSpreadBp' in display_df.columns:
        display_df['SectorRatingSpreadBp'] = display_df['SectorRatingSpreadBp'].apply(lambda x: f"{x:.1f}" if pd.notna(x) and x != '' and str(x) != '0' else "")
        
    # Format date columns
    if 'MaturityDate' in display_df.columns:
        if pd.notna(display_df['MaturityDate']).any():
            display_df['MaturityDate'] = display_df['MaturityDate'].dt.strftime('%Y-%m-%d')
    if 'MarketDataDate' in display_df.columns:
        if pd.notna(display_df['MarketDataDate']).any():
            display_df['MarketDataDate'] = display_df['MarketDataDate'].dt.strftime('%Y-%m-%d %H:%M:%S')
            
    return display_df


def fetch_bond_data(instrument_code, export_file=None):
    """Fetch and properly parse bond pricing data."""
    try:
        response = bond.Definition(
            instrument_code=instrument_code,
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
        
        df = response.data.df
        
        # Parse and reorganize the data
        if not df.empty:
            parsed = parse_bond_description(df.iloc[0]['InstrumentDescription'], instrument_code)
            
            # Create organized DataFrame
            organized_data = {
                'InstrumentCode': instrument_code,
                'Issuer': parsed['issuer'],
                'CouponRate': parsed['coupon_rate'],
                'MaturityDate': parsed['maturity_date'],
                'Currency': parsed['currency'],
                'Price': df.iloc[0].get('Price', None),
                'YieldPercent': df.iloc[0].get('YieldPercent', None),
                'GovernmentSpreadBp': df.iloc[0].get('GovernmentSpreadBp', None),
                'SectorRatingSpreadBp': df.iloc[0].get('SectorRatingSpreadBp', None),
                'MarketDataDate': df.iloc[0].get('MarketDataDate', None),
                'InstrumentDescription': df.iloc[0]['InstrumentDescription']
            }
            
            import pandas as pd
            organized_df = pd.DataFrame([organized_data])
            
            # Format dates
            if 'MaturityDate' in organized_df.columns:
                organized_df['MaturityDate'] = pd.to_datetime(organized_df['MaturityDate'])
            if 'MarketDataDate' in organized_df.columns:
                organized_df['MarketDataDate'] = pd.to_datetime(organized_df['MarketDataDate'])
            
            # Display organized data
            formatted_df = format_bond_data_for_display(organized_df)
            print("📊 Bond Data:")
            print(formatted_df.to_string(index=False))
            
            # Export if requested
            if export_file:
                if export_file == 'auto':
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    export_file = f'data/output/bond_{instrument_code.replace("=", "").replace("/", "_")}_{timestamp}.csv'
                organized_df.to_csv(export_file, index=False)
                print(f"\n✅ Data exported to {export_file}")
        else:
            print("No bond data available")
            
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