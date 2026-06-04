import numpy as np
from rsi import RSI
from macd import MACD

class RSIMACD(RSI,MACD):
    
    def __init__(self, ticker):
        super().__init__(ticker)
        self.indicatortype = 'rsimacd'
    
    def calculate(self):
        """
        Computes the MACD and Signal Line from 'Adj Close' prices.
        """
        RSI.calculate(self)
        MACD.calculate(self)

    def plot(self):
        RSI.plot(self)
        MACD.plot(self)

    def backtest(self):
        required_cols = ['MACD', 'Signal_Line', 'Adj Close', 'Dividends']
        data = self.data
        for col in required_cols:
            if col not in data.columns:
                print(f"Error: Column '{col}' not found in the DataFrame.")  
                return data  

        # Generate buy/sell signals
        data['Signal'] = np.where(data['MACD'] > data['Signal_Line'], 1, -1)  

        # Detect changes in the signal (buy when switching from -1 to 1, sell when 1 to -1)
        data['Signal_Change'] = data['Signal'].diff()  

        # Print trade information
        print("\n--- Trade Log ---")
        no_shares = []
        cash_held = []
        portfolio_values = []
        market_actions = []
        shares_held = 0  
        cash = self.config.analysis_initial_capital
        cost_multiplier = 1 + self.config.tx_cost
        revenue_multiplier = 1 - self.config.tx_cost
        ignore_days = self.config.rsimacd_long_window
        buy_threshold = self.config.rsimacd_buy_threshold
        sell_threshold = self.config.rsimacd_sell_threshold

        print(f"ignore_days: {ignore_days}, initial_capital: {self.config.analysis_initial_capital}, buy_threshold: {buy_threshold}, sell_threshold: {sell_threshold}, transaction_cost: {self.config.tx_cost}")

        for date, row in data.iterrows():
            row_number = data.index.get_loc(date)
            action = 'N'
            current_price = row['Adj Close']/self.currency_factor
            # --- Check Buy Condition ---
            if row['Signal_Change'] == 2 and row_number > ignore_days:  # Buy Signal
                shares_to_buy = int(cash / current_price)  # Buy max shares possible
                print(f"row['RSI']: {row['RSI']}, row['pre-RSI']: {row['pre-RSI']}, buy_threshold: {buy_threshold}, sell_threshold: {sell_threshold}, shares_to_buy: {shares_to_buy}")
                
                if shares_to_buy > 0 and (int(row['RSI']) <= buy_threshold or int(row['pre-RSI']) <= buy_threshold):
                    purchase_cost = shares_to_buy * current_price * cost_multiplier
                    cash -= purchase_cost
                    shares_held = shares_to_buy
                    action = 'Buy-RSIMACD'
                    print(f"{date.date()} BUY  @ {row['Adj Close']:.2f}, Shares Held: {shares_held:.2f}")
            
            elif shares_held > 0  and row['Signal_Change'] == -2:
                if (int(row['RSI']) >= sell_threshold or int(row['pre-RSI']) >= sell_threshold):  # Sell Signal
                    proceeds = shares_held * current_price * revenue_multiplier
                    cash += proceeds
                    shares_held = 0  # Reset shares held
                    action = 'Sell-RSIMACD'
                    print(f"{date.date()} SELL @ {row['Adj Close']:.2f}, Cash: {self.report_currency}{cash:.2f}")

            # --- Process Dividends ---
            if shares_held > 0 and row.get('Dividends', 0) != 0:
                dividend_payout = shares_held * row['Dividends'] / self.currency_factor
                cash += dividend_payout
                print(f"{date} | DIVIDEND: +{self.report_currency}{dividend_payout:.2f} "
                      f"({row['Dividends']:.2f} per share, {shares_held:.4f} shares) | "
                      f"New Capital = {self.report_currency}{cash:.2f}")
                
            market_actions.append(action)
            no_shares.append(shares_held)
            cash_held.append(cash)
            current_value = cash + (shares_held * current_price)
            portfolio_values.append(current_value)

        # --- Final Liquidation (If any shares remain at the end) ---
        if shares_held > 0:
            last_price = data['Close'].iloc[-1]/self.currency_factor
            proceeds = shares_held * last_price * revenue_multiplier
            cash += proceeds
            print(f"[FINAL LIQUIDATION] {data.index[-1]} | SELL (remaining): {shares_held:.4f} shares "
                  f"at {self.report_currency}{last_price:.2f} (-{self.config.tx_cost*100:.2f}% fee) | "
                  f"Proceeds = {self.report_currency}{proceeds:.2f} | Capital after = {self.report_currency}{cash:.2f}")
        
            shares_held = 0.0

        # Update the final portfolio value to reflect possible final liquidation
        portfolio_values[-1] = cash

        # Add results to the DataFrame
        data['Market_activity'] = market_actions
        data['Portfolio Value'] = portfolio_values
        data['Shares Held'] = no_shares
        data['Cash'] = cash_held 
