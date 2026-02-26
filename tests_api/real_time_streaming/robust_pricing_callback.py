#!/usr/bin/env python3
"""
Robust pricing callback function for LSEG real-time streaming.

This module provides a callback function that handles real-time stock updates
with proper error handling for pandas Series objects and various data formats.
"""

import pandas as pd
import numpy as np
from datetime import datetime


def get_value(data):
    """
    Extract value from data which could be a Series, array, or simple value.
    
    Args:
        data: Input data (could be Series, DataFrame, array, or simple value)
        
    Returns:
        Extracted value or None if data is empty/invalid
    """
    if hasattr(data, 'iloc'):  # It's a pandas Series
        return data.iloc[0] if len(data) > 0 else None
    elif isinstance(data, (pd.Series, pd.DataFrame)):
        return data.iloc[0] if len(data) > 0 else None
    elif isinstance(data, np.ndarray):
        return data[0] if len(data) > 0 else None
    else:
        return data


def pricing_callback(updated_data, ric, stream):
    """
    Callback function to process stock updates in real-time.
    
    This function is automatically called by the LSEG Data Library whenever
    new market data arrives for the subscribed instruments.
    
    Parameters:
    -----------
    updated_data : dict
        Dictionary containing field:value pairs that have been updated
        Example: {'BID': 98.45, 'ASK': 98.50, 'LAST_PRICE': 98.47}
    
    ric : str
        The instrument identifier (RIC) that was updated
        Example: 'LVMH.PA'
    
    stream : PricingStream
        The stream object that allows interaction with the streaming service
    """
    # Get current timestamp for logging
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Print header with timestamp and instrument
    print(f'\n[{timestamp}] Stock ({ric}) Update:')
    
    # Process bid price if available
    if 'BID' in updated_data:
        bid_price = get_value(updated_data['BID'])
        if bid_price is not None:
            try:
                print(f'  Bid Price: EUR {float(bid_price):.2f}')
            except (ValueError, TypeError):
                print(f'  Bid Price: EUR {bid_price}')
    
    # Process ask price if available
    if 'ASK' in updated_data:
        ask_price = get_value(updated_data['ASK'])
        if ask_price is not None:
            try:
                print(f'  Ask Price: EUR {float(ask_price):.2f}')
                
                # Calculate and display spread if we have both bid and ask
                if 'BID' in updated_data:
                    bid_price = get_value(updated_data['BID'])
                    if bid_price is not None:
                        try:
                            spread = float(ask_price) - float(bid_price)
                            spread_pct = (spread / float(ask_price)) * 100 if float(ask_price) != 0 else 0
                            print(f'  Spread: EUR {spread:.2f} ({spread_pct:.2f}%)')
                        except (ValueError, TypeError):
                            pass
            except (ValueError, TypeError):
                print(f'  Ask Price: EUR {ask_price}')
    
    # Process last traded price
    if 'LAST_PRICE' in updated_data:
        last_price = get_value(updated_data['LAST_PRICE'])
        if last_price is not None:
            try:
                print(f'  Last Trade: EUR {float(last_price):.2f}')
            except (ValueError, TypeError):
                print(f'  Last Trade: EUR {last_price}')
    
    # Process trading volume
    if 'VOLUME' in updated_data:
        volume = get_value(updated_data['VOLUME'])
        if volume is not None:
            try:
                print(f'  Volume: {int(volume):,} shares')
            except (ValueError, TypeError):
                print(f'  Volume: {volume} shares')
    
    # Process daily price change
    if 'NETCHNG_1' in updated_data:
        change = get_value(updated_data['NETCHNG_1'])
        pct_change = get_value(updated_data.get('PCTCHNG', 0))
        if change is not None:
            try:
                print(f'  Daily Change: EUR {float(change):.2f} ({float(pct_change):.2f}%)')
            except (ValueError, TypeError):
                print(f'  Daily Change: EUR {change} ({pct_change}%)')
    
    # Process market depth information
    if 'BID_SIZE' in updated_data:
        bid_size = get_value(updated_data["BID_SIZE"])
        if bid_size is not None:
            try:
                print(f'  Bid Size: {int(bid_size)} shares')
            except (ValueError, TypeError):
                print(f'  Bid Size: {bid_size} shares')
    
    if 'ASK_SIZE' in updated_data:
        ask_size = get_value(updated_data["ASK_SIZE"])
        if ask_size is not None:
            try:
                print(f'  Ask Size: {int(ask_size)} shares')
            except (ValueError, TypeError):
                print(f'  Ask Size: {ask_size} shares')


if __name__ == "__main__":
    # Example usage (for testing)
    print("This is a callback function module.")
    print("Import and use pricing_callback() in your streaming code.")
    print("\nExample:")
    print("from utilities.robust_pricing_callback import pricing_callback")
    print("stream = ld.open_pricing_stream(universe=['LVMH.PA'], on_data=pricing_callback)")