import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from indicator import Indicator

class RSI(Indicator):
    
    def __init__(self, ticker):
        print ('RSI-init')
        super().__init__(ticker)
        self.indicatortype = 'rsi'
        
    def calculate(self):
        """
        Calculates the Relative Strength Index (RSI) for the fetched data,
        adding several columns to the DataFrame for tracking price changes,
        gains, losses, and the RSI itself.

        Returns:
            pd.DataFrame: Data with RSI and related columns.
        """
        print ('RSI-calculate')
        if self.data is None:
            print("No data available. Please run get_data() first.")
            return None

        data = self.data
        period = self.config.rsi_period
        
        # Calculate day-to-day price changes
        delta = data['Close'].diff(1)
        data['Delta'] = delta

        # Separate gains and losses
        gain = np.where(delta > 0, delta, 0.0)
        loss = np.where(delta < 0, -delta, 0.0)
        data['Gain'] = gain
        data['Loss'] = loss

        # Exponential weighted means (Wilder's smoothing approximation)
        avg_gain = pd.Series(gain, index=data.index).ewm(alpha=1/period, min_periods=period, adjust=False).mean()
        avg_loss = pd.Series(loss, index=data.index).ewm(alpha=1/period, min_periods=period, adjust=False).mean()
        data['Avg Gain'] = avg_gain
        data['Avg Loss'] = avg_loss

        # Calculate RSI
        rs = avg_gain / avg_loss
        data['RSI'] = 100 - (100 / (1 + rs))
        # Previous day's RSI for crossover detection
        data['pre-RSI'] = data['RSI'].shift(1, fill_value=0)


    def plot(self, rsi_column='RSI'):
        """
        Plots a two-panel chart:
         - Top: Price chart with actual buy/sell markers.
         - Bottom: RSI chart with RSI-based buy/sell signals and threshold lines.

        Parameters:
            rsi_column (str): The name of the RSI column (default 'RSI').
        """
        print ('RSI - Plot')
        if self.data is None:
            print("No data available. Please run get_data() and calculate_rsi() first.")
            return

        rsi_buy_threshold = self.config.rsi_buy_threshold
        rsi_sell_threshold = self.config.rsi_sell_threshold
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8))

        # === Price Chart ===
        ax1.plot(self.data.index, self.data['Close'], label="Price", color='blue')
        ax1.set_title('Price Chart')
        ax1.set_ylabel('Price (USD)')

        # Plot actual trade points if available in 'Market_activity'
        actual_buys = self.data[self.data.get('Market_activity') == 'B']
        actual_sells = self.data[self.data.get('Market_activity') == 'S']

        ax1.scatter(actual_buys.index, actual_buys['Close'], marker='^',
                    color='green', label="Actual Buy", zorder=5)
        ax1.scatter(actual_sells.index, actual_sells['Close'], marker='v',
                    color='red', label="Actual Sell", zorder=5)
        ax1.legend()

        # === RSI Chart ===
        ax2.plot(self.data.index, self.data[rsi_column], label=rsi_column, color='orange')
        ax2.set_title('RSI Chart')
        ax2.set_ylabel('RSI')

        # RSI Threshold Lines
        ax2.axhline(rsi_sell_threshold, color='red', linestyle='--',
                    label=f"Overbought ({rsi_sell_threshold})")
        ax2.axhline(rsi_buy_threshold, color='green', linestyle='--',
                    label=f"Oversold ({rsi_buy_threshold})")

        # RSI Signals (Buy/Sell)
        rsi_buys = self.data[self.data.get('Buy Signal') == True]
        rsi_sells = self.data[self.data.get('Sell Signal') == True]

        ax2.scatter(rsi_buys.index, rsi_buys[rsi_column], marker='^',
                    color='green', label="RSI Buy Signal", zorder=5)
        ax2.scatter(rsi_sells.index, rsi_sells[rsi_column], marker='v',
                    color='red', label="RSI Sell Signal", zorder=5)
        ax2.legend()

        plt.tight_layout()
        plt.show()

    def backtest(self):
        """
        Backtests an RSI-based trading strategy on the available data.

        Strategy:
          - BUY when RSI crosses above the buy threshold.
          - SELL when RSI crosses below the sell threshold.
          - Includes transaction costs (as a percentage of trade value).

        Returns:
            pd.DataFrame: DataFrame updated with trade signals, portfolio values, and cash.
        """
        print ('RSI-Backtest')
        if self.data is None:
            print("No data available. Please run get_data() and calculate_rsi() first.")
            return

        ignore_days = self.config.rsi_period
        initial_capital = self.config.analysis_initial_capital
        buy_threshold = self.config.rsi_buy_threshold
        sell_threshold = self.config.rsi_sell_threshold
        transaction_cost = self.config.tx_cost
        
        data = self.data
        # --- Generate Signals ---
        data['Buy Signal'] = (data['RSI'] >= buy_threshold) & (data['pre-RSI'] < buy_threshold)
        data['Sell Signal'] = (data['RSI'] < sell_threshold) & (data['pre-RSI'] >= sell_threshold)

        # --- Initialize Portfolio State ---
        cash = initial_capital
        shares_held = 0
        no_shares = []
        cash_held = []
        portfolio_values = []
        market_actions = []
        cost_multiplier = 1 + transaction_cost

        # --- Daily Backtest Loop ---
        for index, row in data.iterrows():
            current_price = row['Close'] / self.currency_factor
            action = 'N'  # Default action: No trade
            row_number = data.index.get_loc(index)

            # --- Check Buy Condition ---
            if row['Buy Signal'] and shares_held == 0 and row_number > ignore_days:
                cost_multiplier = 1 + transaction_cost
                if cash > 0:
                    shares_to_buy = int(cash / (current_price * cost_multiplier))
                    if shares_to_buy > 0:
                        purchase_cost = shares_to_buy * current_price * cost_multiplier
                        cash -= purchase_cost
                        shares_held = shares_to_buy
                        action = 'Buy-RSI'
                        print(f"{index} | BUY: {shares_to_buy:.4f} shares at {self.report_currency}{current_price:.2f} "
                              f"(+{transaction_cost*100:.2f}% fee) | Cost = {self.report_currency}{purchase_cost:.2f} | "
                              f"Remaining Capital = {self.report_currency}{cash:.2f}")

            # --- Check Sell Condition ---
            elif row['Sell Signal'] and shares_held > 0:
                revenue_multiplier = 1 - transaction_cost
                proceeds = shares_held * current_price * revenue_multiplier
                cash += proceeds
                print(f"{index} | SELL: {shares_held:.4f} shares at {self.report_currency}{current_price:.2f} "
                      f"(-{transaction_cost*100:.2f}% fee) | Proceeds = {self.report_currency}{proceeds:.2f} | "
                      f"Capital after = {self.report_currency}{cash:.2f}")
                shares_held = 0
                action = 'Sell-RSI'

            # --- Process Dividends (if any) ---
            if shares_held > 0 and row.get('Dividends', 0) != 0:
                dividend_payout = shares_held * row['Dividends'] / self.currency_factor
                cash += dividend_payout
                print(f"{index} | DIVIDEND: +{self.report_currency}{dividend_payout:.2f} "
                      f"({row['Dividends']:.2f} per share, {shares_held:.4f} shares) | "
                      f"New Capital = {self.report_currency}{cash:.2f}")

            market_actions.append(action)
            no_shares.append(shares_held)
            cash_held.append(cash)

            current_value = cash + (shares_held * current_price)
            portfolio_values.append(current_value)

        # --- Final Liquidation (if any shares remain) ---
        if shares_held > 0:
            last_price = data['Close'].iloc[-1] / self.currency_factor
            revenue_multiplier = 1 - transaction_cost
            proceeds = shares_held * last_price * revenue_multiplier
            cash += proceeds
            print(f"[FINAL LIQUIDATION] {data.index[-1]} | SELL (remaining): {shares_held:.4f} shares "
                  f"at {self.report_currency}{last_price:.2f} (-{transaction_cost*100:.2f}% fee) | "
                  f"Proceeds = {self.report_currency}{proceeds:.2f} | Capital after = {self.report_currency}{cash:.2f}")
            shares_held = 0

        portfolio_values[-1] = cash

        # Add results to the DataFrame
        data['Market_activity'] = market_actions
        data['Portfolio Value'] = portfolio_values
        data['Shares Held'] = no_shares
        data['Cash'] = cash_held
    

