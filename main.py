import os
from rsi import RSI
from macd import MACD
from rsimacd import RSIMACD

def get_method():
    method = input("Would you like to use RSI(1), MACD(2) or MACD&RSI(3) : ").upper()
    if method == "RSI" or method == "R" or method == "1":
        print("RSI")
        return "RSI"
    elif method == "MACD" or method == "M" or method == "2":
        print("MACD")
        return "MACD"
    elif method == "MACD&RSI" or method == "RSI&MACD" or method == "MR" or method == "RM" or method == "3":
        print("MACD&RSI")
        return "RSIMACD"
    else:
        print("Invalid choice\nChoose either RSI, MACD or RSI&MACD\n")
        return get_method()

def run_backtest(ticker,selected_method):
    # create output subfolder if not exists
    os.makedirs('output', exist_ok=True)
    
    try:
        trading = None
        
        if selected_method == "RSI":       
            trading = RSI (ticker)
        elif selected_method == "MACD":
            # 2) Calculate RSI
            trading = MACD (ticker)
        elif selected_method == "RSIMACD":
            # 2) Calculate RSI & MACD
            trading = RSIMACD (ticker)
        
        trading.calculate()
        trading.backtest()
        trading.final_value()
        trading.save_data()
       
    except ValueError as error:
        # Handle the ValueError and print an error message
        print("Error occurred:", ticker, ", error:", error)
        
if __name__ == "__main__":
    # Example parameters
    ticker = (input('Enter Ticker (default = GSK.L) >> ')).upper()
    if ticker == "":
        ticker = 'GSK.L'
    
    selected_method = get_method()

    run_backtest(ticker,selected_method)
    