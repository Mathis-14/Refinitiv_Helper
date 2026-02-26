# Refinitiv CLI Tool - Comprehensive User Guide

## Overview

The Refinitiv CLI Tool is a powerful command-line interface that I created for financial instrument discovery and data import. It provides access to Refinitiv's comprehensive financial data through a simple, intuitive interface.

## Quick Start

### Prerequisites
- Python 3.8+
- Refinitiv Data Library installed
- Valid Refinitiv API credentials configured

## Command Structure

```
refinitiv_cli.py <command> [subcommand] [options] [arguments]
```

## Available Commands

### 1. Instruments Discovery (NEW)

#### Bond Discovery
Discover and import bonds by country with advanced filtering.

**Basic Usage:**
```bash
python refinitiv_cli.py instruments bonds <country_code>
```

**Examples:**

1. **Discover US government bonds:**
```bash
python refinitiv_cli.py instruments bonds US --type government
```

2. **Discover French bonds (all types):**
```bash
python refinitiv_cli.py instruments bonds FR
```

3. **Limit to top 5 German bonds:**
```bash
python refinitiv_cli.py instruments bonds DE --top 5
```

4. **Export Japanese bonds to CSV:**
```bash
python refinitiv_cli.py instruments bonds JP --export auto
```

**Supported Countries:**
- `US` - United States
- `FR` - France  
- `DE` - Germany
- `GB` - United Kingdom
- `JP` - Japan

**Bond Types:**
- `government` - Sovereign bonds
- `tips` - Treasury Inflation-Protected Securities (US only)
- `agencies` - Government agency bonds (US only)
- `btans` - Medium-term French bonds
- `btfs` - Short-term French bonds

**Options:**
- `--type TYPE` - Filter by bond type
- `--top N` - Limit to top N results
- `--export FILE` - Export to CSV (use "auto" for automatic naming)

### 2. Bond Data
Fetch data for specific bonds.

**Usage:**
```bash
python refinitiv_cli.py bond <instrument_code> [--export FILE]
```

**Examples:**

1. **Fetch US 10-Year Treasury data:**
```bash
python refinitiv_cli.py bond US10YT=RR
```

2. **Export bond data with auto-naming:**
```bash
python refinitiv_cli.py bond US5YT=RR --export auto
```

3. **Export to specific file:**
```bash
python refinitiv_cli.py bond FR10YT=RR --export my_bonds.csv
```

**Common Bond RICs:**
- `US1YT=RR` - US 1-Year Treasury
- `US5YT=RR` - US 5-Year Treasury  
- `US10YT=RR` - US 10-Year Treasury
- `US30YT=RR` - US 30-Year Treasury
- `FR10YT=RR` - France 10-Year OAT
- `DE10YT=RR` - Germany 10-Year Bund
- `GB10YT=RR` - UK 10-Year Gilt
- `JP10YT=RR` - Japan 10-Year JGB

### 3. Option Data
Fetch option pricing data.

**Usage:**
```bash
python refinitiv_cli.py option <instrument_code> [--export FILE]
```

**Examples:**

1. **Fetch option data:**
```bash
python refinitiv_cli.py option AAPLA192405000.U
```

2. **Export option data:**
```bash
python refinitiv_cli.py option MSFT240621C00400000.O --export auto
```

**Option RIC Format:**
`[Underlying][Expiration][Type][Strike].[Exchange]`

### 4. FX Data
Fetch foreign exchange data.

**Usage:**
```bash
python refinitiv_cli.py fx <currency_pair1> <currency_pair2> ... [--export FILE]
```

**Examples:**

1. **Fetch single currency pair:**
```bash
python refinitiv_cli.py fx EUR=
```

2. **Fetch multiple currency pairs:**
```bash
python refinitiv_cli.py fx EUR= JPY= GBP=
```

3. **Export FX data:**
```bash
python refinitiv_cli.py fx EUR= USD= --export auto
```

**Common FX RICs:**
- `EUR=` - Euro
- `JPY=` - Japanese Yen
- `GBP=` - British Pound
- `CHF=` - Swiss Franc
- `AUD=` - Australian Dollar
- `CAD=` - Canadian Dollar

### 5. Equity Data
Fetch equity pricing and fundamental data.

**Usage:**
```bash
python refinitiv_cli.py equity <ticker1> <ticker2> ... [--export FILE]
```

**Examples:**

1. **Fetch single stock:**
```bash
python refinitiv_cli.py equity AAPL.O
```

2. **Fetch multiple stocks:**
```bash
python refinitiv_cli.py equity AAPL.O MSFT.O TSLA.O
```

3. **Export equity data:**
```bash
python refinitiv_cli.py equity AAPL.O MSFT.O --export auto
```

**Common Equity RICs:**
- `AAPL.O` - Apple (NASDAQ)
- `MSFT.O` - Microsoft (NASDAQ)
- `TSLA.O` - Tesla (NASDAQ)
- `VOD.L` - Vodafone (London)
- `MC.PA` - LVMH (Paris)
- `SAP.DE` - SAP (Germany)

### 6. News Data
Fetch financial news headlines.

**Usage:**
```bash
python refinitiv_cli.py news <query> [--export FILE]
```

**Examples:**

1. **Search for Apple news:**
```bash
python refinitiv_cli.py news "AAPL.O"
```

2. **Search for technology sector news:**
```bash
python refinitiv_cli.py news "technology"
```

3. **Export news results:**
```bash
python refinitiv_cli.py news "Federal Reserve" --export auto
```

**Query Tips:**
- Use quotes for exact phrases
- Combine terms with AND/OR
- Use tickers for company-specific news
- Add sector keywords (technology, finance, etc.)

## Data Fields

### Bond Data Fields (Enhanced Parsing)

The CLI now features **enhanced bond data parsing** that automatically extracts and organizes bond information from the InstrumentDescription field:

**Parsed Fields:**
- `InstrumentCode` - Bond RIC (e.g., `JP2YT=RR`)
- `Issuer` - Bond issuer (e.g., `JPGV`, `UST`)
- `Currency` - Bond currency (extracted from RIC)
- `CouponRate` - Annual coupon rate (parsed and formatted as percentage)
- `MaturityDate` - Bond maturity date (parsed as YYYY-MM-DD)
- `Price` - Current market price (formatted to 3 decimal places)
- `YieldPercent` - Yield to maturity (formatted as percentage)
- `GovernmentSpreadBp` - Spread over government bonds (basis points)
- `SectorRatingSpreadBp` - Sector-specific spread (basis points)
- `MarketDataDate` - Date of market data (YYYY-MM-DD HH:MM:SS)
- `InstrumentDescription` - Original raw description

**Example Output:**
```
InstrumentCode Issuer Currency CouponRate MaturityDate   Price YieldPercent
      JP2YT=RR   JPGV       JP     1.300%   2028-01-02 100.159       1.215%
      JP5YT=RR   JPGV       JP     1.600%   2030-12-20 100.082       1.581%
```

**Parsing Capabilities:**
- **Date Format Detection**: Handles DD/MM/YY, MM/DD/YY, and YYYY-MM-DD formats
- **Currency Extraction**: Automatically extracts from instrument code
- **Coupon Rate Conversion**: Converts string rates to numeric values
- **Error Handling**: Gracefully handles malformed data
- **Terminal Formatting**: Properly formatted output with percentages and dates

### Option Data Fields
- `InstrumentCode` - Option RIC
- `ExerciseType` - Exercise type
- `OptionType` - Call or Put
- `ExerciseStyle` - Exercise style
- `EndDate` - Expiration date
- `StrikePrice` - Strike price
- `MarketValueInDealCcy` - Market value
- `VolatilityPercent` - Implied volatility
- `DeltaPercent` - Delta
- `GammaPercent` - Gamma
- `ThetaPercent` - Theta
- `RhoPercent` - Rho
- `ErrorMessage` - Any error messages

### FX Data Fields
- `BID` - Bid price
- `ASK` - Ask price
- `TR.Revenue` - Revenue data

### Equity Data Fields
- `TR.Revenue` - Company revenue
- `TR.GrossProfit` - Gross profit

### News Data Fields
- Headline text
- Publication date
- Source information
- Relevance score

## Export Functionality

### Auto-naming Convention
When using `--export auto`, files are named using the pattern:

```
{asset_class}_{description}_{timestamp}.csv
```

**Examples:**
- `bond_US5YTRR_20240315_143022.csv`
- `equity_AAPL.O_MSFT.O_20240315_143022.csv`
- `fx_EUR_USD_20240315_143022.csv`
- `news_RAAPL.O__LanguageLEN_20240315_143022.csv`

### Export Locations
All exports are saved to the `data/output/` directory, which is created automatically.

## Error Handling

### Common Errors and Solutions

1. **Invalid Country Code:**
```
Error: Country 'XYZ' not supported. Available: US, FR, DE, GB, JP
```
**Solution:** Use one of the supported country codes.

2. **Invalid Bond Type:**
```
Error: Bond type 'corporate' not available for United States. Available: government, tips, agencies
```
**Solution:** Check available bond types for the specific country.

3. **Invalid Instrument Code:**
```
Error: Could not fetch data for INVALID_CODE
```
**Solution:** Verify the instrument RIC format.

4. **Authentication Failed:**
```
Error: Authentication failed. Check your API configuration.
```
**Solution:** Ensure Refinitiv credentials are properly configured.

## Best Practices

### Session Management
- The CLI automatically opens and closes sessions
- Each command runs in its own session
- Sessions are properly cleaned up even if errors occur

### Rate Limiting
- Be aware of Refinitiv API rate limits
- Limit frequent requests to avoid hitting limits
- Use `--top` parameter to limit result sizes

### Data Export
- Use `--export auto` for automatic timestamp-based filenames
- Exports are saved to `data/output/` directory
- CSV format is used for easy import into other tools
- **New**: Bond data is now properly parsed and organized in exports

### Error Recovery
- Check error messages for specific guidance
- Verify instrument codes and country codes
- Ensure proper API authentication
- **New**: Review skipped bonds list for parsing issues

### Bond Data Parsing
- **Date Formats**: Supports DD/MM/YY, MM/DD/YY, and YYYY-MM-DD
- **Currency Extraction**: Automatically extracted from instrument codes
- **Error Handling**: Bonds with parsing issues are skipped and reported
- **Terminal Display**: Properly formatted with percentages and dates


## Configuration

### Environment Setup
Ensure you have the Refinitiv Data Library properly configured:

```bash
# Set your Refinitiv credentials
export RD_LIBRARY_CLIENT_ID="your_client_id"
export RD_LIBRARY_CLIENT_SECRET="your_client_secret"
```

### Directory Structure
```
Refinitiv/
├── data/
│   └── output/          # Exported CSV files
├── docs/                # Documentation
├── scripts/             # Example scripts
├── utilities/           # Utility functions
├── refinitiv_cli.py     # Main CLI tool
└── README.md            # Project overview
```

## Troubleshooting

### Common Issues

**1. Command not found:**
```bash
zsh: command not found: python
```
**Solution:** Use `python3` instead of `python`.

**2. Module not found:**
```
ModuleNotFoundError: No module named 'lseg'
```
**Solution:** Install the Refinitiv Data Library: `pip install lseg-data`.

**3. Authentication errors:**
```
Error opening session: Authentication failed
```
**Solution:** Configure your Refinitiv credentials as environment variables.

**4. Rate limit exceeded:**
```
Error: Rate limit exceeded
```
**Solution:** Wait before making additional requests or reduce request frequency.

## ✨ Recent Enhancements

###  Bond Data Parsing (Implemented)
- **Enhanced Data Extraction**: Automatically parses InstrumentDescription field
- **Improved Structure**: Populates empty fields with extracted data
- **Better Formatting**: Properly formatted terminal output and CSV exports
- **Robust Error Handling**: Gracefully handles parsing failures
- **Date Conversion**: Converts dates to proper datetime objects

###  Data Organization Improvements
- **Logical Column Order**: Reorganized columns for better readability
- **Percentage Formatting**: Adds % signs to rates in terminal display
- **Decimal Precision**: Consistent 3-decimal formatting for prices
- **Date Formatting**: Standardized YYYY-MM-DD format for dates
- **Error Reporting**: Clear reporting of skipped bonds

##  Future Enhancements

### Planned Features
- Additional asset classes (commodities, indices)
- Advanced filtering options (yield ranges, maturity ranges)
- Portfolio analytics integration
- Multiple export formats (JSON, Excel)
- Enhanced error recovery
- Rate limit monitoring and management

### Roadmap
1. **Phase 1**: Current bond-focused implementation
2. **Phase 2**: Expanded asset class coverage
3. **Phase 3**: Advanced filtering and analytics
4. **Phase 4**: Enhanced export and reporting

##  Command Reference

### Quick Reference Table

| Command | Description | Example |
|---------|-------------|---------|
| `instruments bonds` | Discover bonds by country | `python refinitiv_cli.py instruments bonds US` |
| `bond` | Fetch bond data | `python refinitiv_cli.py bond US10YT=RR` |
| `option` | Fetch option data | `python refinitiv_cli.py option AAPLA192405000.U` |
| `fx` | Fetch FX data | `python refinitiv_cli.py fx EUR= JPY=` |
| `equity` | Fetch equity data | `python refinitiv_cli.py equity AAPL.O MSFT.O` |
| `news` | Fetch news | `python refinitiv_cli.py news "Federal Reserve"` |

### Option Reference

| Option | Description | Example |
|--------|-------------|---------|
| `--type TYPE` | Filter bond type | `--type government` |
| `--top N` | Limit results | `--top 5` |
| `--export FILE` | Export to CSV | `--export auto` |
| `--export path` | Custom export path | `--export my_data.csv` |

## Learning Resources

### Instrument Quoting Conventions

**Bonds:**
- Format: `[Country][Maturity][Type]=RR`
- Examples: `US10YT=RR`, `FR5YT=RR`, `DE10YT=RR`

**Equities:**
- Format: `[Ticker].[Exchange]`
- Examples: `AAPL.O`, `MSFT.O`, `VOD.L`

**Options:**
- Format: `[Underlying][Expiration][Type][Strike].[Exchange]`
- Examples: `AAPLA192405000.U`, `MSFT240621C00400000.O`

**FX:**
- Format: `[Currency]=`
- Examples: `EUR=`, `JPY=`, `GBP=`


### Version History
- **v1.1**: Enhanced bond data parsing with automatic field extraction
- **v1.0**: Initial release with basic functionality
