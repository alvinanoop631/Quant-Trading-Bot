import os
from strategies.rsi import RSI
from strategies.macd import MACD
from strategies.rsimacd import RSIMACD
import pandas as pd


if __name__ == "__main__":

# Open the CSV file
    df = pd.read_csv('../data/ftse100.csv')
    
    # Iterate through each row using iterrows()
    for index, row in df.iterrows():
        # Access columns by their names, e.g., row['column_name']
        print("Row index:", index, "Data:", row.to_dict())
    
    # Alternatively, if you just want to iterate over a specific column (which will be a list)
    column_data = df['FTSE100'].tolist()
    
    # create output subfolder if not exists
    os.makedirs('output', exist_ok=True)
    
    start = True
    
    for ticker in column_data:
        print("Ticker:", ticker)
        
        # if ticker == "MKS.L" and not start:
        #     start = True

        if start:
            try:
                trading = RSI (ticker)
                trading.calculate()
                trading.backtest()
                trading.final_value()
                trading.save_data()
                
                trading = MACD (ticker)
                trading.calculate()
                trading.backtest()
                trading.final_value()
                trading.save_data()
                
                trading = RSIMACD (ticker)        
                trading.calculate()
                trading.backtest()
                trading.final_value()
                trading.save_data()
                
            except ValueError as error:
                # Handle the ValueError and print an error message
                print("Error occurred:", ticker, ", error:", error)
    