import numpy as np
import matplotlib.pyplot as plt
from indicator import Indicator

class MACD(Indicator):

    def __init__(self, ticker):
        super().__init__(ticker)
        self.indicatortype = 'macd'
        
    def calculate(self):
        """
        Computes the MACD and Signal Line from 'Adj Close' prices.
        """
        if self.data is None:
            print("No data available. Please run get_data() first.")
            return None

        short_window = self.config.macd_short_window
        long_window = self.config.macd_long_window
        signal_window = self.config.macd_signal_window
        
        data = self.data
        data['EMA_12'] = data['Adj Close'].ewm(span=short_window, adjust=False).mean()  # 12-day EMA
        data['EMA_26'] = data['Adj Close'].ewm(span=long_window, adjust=False).mean()  # 26-day EMA
        data['MACD'] = data['EMA_12'] - data['EMA_26']  # MACD line
        data['Signal_Line'] = data['MACD'].ewm(span=signal_window, adjust=False).mean()  # Signal line

    def plot(self):
        """
        Plots a combined chart with three subplots:
          1. Stock Price with Buy/Sell signals.
          2. MACD and Signal Line.
          3. Cumulative Portfolio Value.
        """
        if self.data is None:
            print("No data available. Please run get_data() and calculate_MACD() first.")
            return

        data = self.data.copy()
        fig, axs = plt.subplots(3, 1, figsize=(12, 12), sharex=True)

        # --- Plot Stock Price with Buy/Sell Signals ---
        buy_points = data[data['Signal_Change'] == 2]
        sell_points = data[data['Signal_Change'] == -2]
        axs[0].plot(data.index, data['Adj Close'], label='Stock Price', color='blue')
        axs[0].scatter(buy_points.index, buy_points['Adj Close'], marker='^', color='green', s=100, label='Buy Signal')
        axs[0].scatter(sell_points.index, sell_points['Adj Close'], marker='v', color='red', s=100, label='Sell Signal')
        axs[0].set_title('Stock Price with Buy/Sell Signals')
        axs[0].set_ylabel('Price (USD)')
        axs[0].legend()
        axs[0].grid(True)

        # --- Plot MACD and Signal Line ---
        axs[1].plot(data.index, data['MACD'], label='MACD', color='blue')
        axs[1].plot(data.index, data['Signal_Line'], label='Signal Line', color='red')
        axs[1].axhline(0, color='gray', linestyle='--', linewidth=0.5)
        axs[1].set_title('MACD Indicator')
        axs[1].set_ylabel('MACD Value')
        axs[1].legend()
        axs[1].grid(True)

        # --- Plot Cumulative Portfolio Value ---
        if 'Portfolio Value' in data.columns:
            axs[2].plot(data.index, data['Portfolio Value'], label='Strategy Equity Curve', color='green')
            axs[2].set_title('Backtest Results - Cumulative Portfolio Value (With Dividends)')
            axs[2].set_xlabel('Date')
            axs[2].set_ylabel('Portfolio Value (USD)')
            axs[2].legend()
            axs[2].grid(True)
        else:
            axs[2].text(0.5, 0.5, 'No backtest results available.', ha='center', va='center')
            axs[2].set_title('Backtest Results')

        plt.tight_layout()
        plt.show()

    def backtest(self):
        """
        Backtests the MACD strategy using real dividends from yfinance.
        - Generates buy/sell signals based on MACD vs. Signal Line.
        - Computes strategy returns and cumulative performance.
        - Includes daily portfolio value.
        - Uses actual dividends and reinvests based on shares held.
        - Prints each buy and sell trade.
        """
        if self.data is None:
            print("No data available. Please run get_data() and calculate_MACD() first.")
            return

        data = self.data
        
        initial_capital = self.config.analysis_initial_capital
        ignore_days = self.config.macd_long_window
        transaction_cost = self.config.tx_cost
        
        required_cols = ['MACD', 'Signal_Line', 'Adj Close', 'Dividends']
        for col in required_cols:
            if col not in data.columns:
                print(f"Error: Column '{col}' not found in the DataFrame.")
                return data

        # Generate buy/sell signals
        data['Signal'] = np.where(data['MACD'] > data['Signal_Line'], 1, -1)
        data['Signal_Change'] = data['Signal'].diff()

        print("\n--- Trade Log ---")
        shares_held = 0
        cash = initial_capital
        no_shares = []
        cash_held = []
        portfolio_values = []
        market_actions = []
        cost_multiplier = 1 + transaction_cost

        for index, row in data.iterrows():
            current_price = row['Adj Close'] / self.currency_factor
            row_number = data.index.get_loc(index)
            action = 'N'
            # --- Buy Condition: Signal changes from -1 to 1 (difference of 2)
            if row['Signal_Change'] == 2 and row_number > ignore_days:
                shares_to_buy = int(cash / (current_price * cost_multiplier))
                if shares_to_buy > 0:
                    purchase_cost = shares_to_buy * current_price * cost_multiplier
                    cash -= purchase_cost
                    shares_held = shares_to_buy
                    action = 'Buy-MACD'
                    print(f"{index.date()} BUY  @ {row['Adj Close']:.2f}, Shares Held: {shares_held:.2f}")
            # --- Sell Condition: Signal changes from 1 to -1 (difference of -2)
            elif row['Signal_Change'] == -2 and shares_held > 0:
                revenue_multiplier = 1 - transaction_cost
                proceeds = shares_held * current_price * revenue_multiplier
                cash += proceeds
                shares_held = 0
                action = 'Sell-MACD'
                print(f"{index.date()} SELL @ {row['Adj Close']:.2f}, Cash: {self.report_currency}{cash:.2f}")

            # --- Process Dividends ---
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

        data['Market_activity'] = market_actions
        data['Portfolio Value'] = portfolio_values
        data['Shares Held'] = no_shares
        data['Cash'] = cash_held
