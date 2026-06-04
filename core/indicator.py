import yfinance as yf
import numpy as np
import os
from datetime import datetime
from config import Config
import csv

class Indicator:
    def __init__(self, ticker):
        """
        Base Indicator class for fetching historical stock data.

        Parameters:
            ticker (str): Stock symbol (e.g., "AAPL").
        """
        print ('Indicator-Init')
        self.config = Config()
        self.ticker = ticker
        self.period = self.config.analysis_period
        self.data = None
        self.currency_factor = 1  # Default factor
        self.interval = self.config.analysis_interval
        self.get_data()
        self.indicatortype = 'Generic'

    def get_data(self):
        """
        Fetches historical stock data using yfinance.
        Checks currency to adjust the currency factor, and
        handles missing 'Adj Close' values.

        Returns:
            pd.DataFrame: Historical price data.
        """
        print ('Indicator-data')
        stock = yf.Ticker(self.ticker)
        info = stock.info
        self.currency = info.get('currency')
        print("Currency:", self.currency)
        if self.currency == "GBp":
            self.currency_factor = 100
            self.report_currency = "£"
        elif self.currency == "USD":
            self.currency_factor = 1
            self.report_currency = "$"

        self.data = stock.history(period=self.period, interval=self.interval)
        if self.data.empty:
            print("Warning: No data returned for the specified ticker/date range.")
            raise ValueError("Warning: No data returned for the specified ticker/date range.")

        if 'Adj Close' not in self.data.columns:
            self.data['Adj Close'] = self.data.get('Close', np.nan)
            
    def final_value(self):
        print ('Indicator-final value')
        data = self.data
        final_value = data['Portfolio Value'].iloc[-1]
        total_return = (final_value - self.config.analysis_initial_capital) / self.config.analysis_initial_capital * 100
    
        print("\n===== BACKTEST RESULTS =====")
        print(f"Initial Capital:      {self.report_currency}{self.config.analysis_initial_capital}")
        print(f"Final Portfolio Value: {self.report_currency}{final_value:.2f}")
        print(f"Total Return:         {total_return:.2f}%")
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        file = open('output/run_log.csv', mode='a', newline='')
        writer = csv.writer(file)
        writer.writerow([timestamp,self.ticker, self.indicatortype, round(final_value,2),round(total_return,2)])
        file.close()

    def save_data(self):
        print ('Indicator-Save data')
        data = self.data
        os.makedirs('output/'+self.ticker, exist_ok=True)
        # Get the current timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")  # Format: YYYYMMDD_HHMMSS
        data.to_csv('output/'+self.ticker+'/'+self.ticker+' '+self.indicatortype+' '+timestamp+'.csv')