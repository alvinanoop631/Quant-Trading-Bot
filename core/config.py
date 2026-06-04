import json

class Config:
    def __init__(self, config_path='../config/config.json'):
        print ('Config-Init')
        self.config_path = config_path
        self.load_config()

    def load_config(self):
        # Attempt to load the configuration file
        print ('Config-Load')
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found at: {self.config_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Error decoding JSON from the configuration file: {e}")

        # Load analysis configuration
        analysis = config.get('analysis', {})
        self.analysis_period = analysis.get('period')
        self.analysis_interval = analysis.get('interval')
        self.analysis_initial_capital = int(analysis.get('initial_capital'))

        # Load transaction cost
        self.tx_cost = float(config.get('transaction', {}).get('cost'))

        # Load RSI configuration
        rsi = config.get('rsi', {})
        self.rsi_buy_threshold = int(rsi.get('buy_threshold'))
        self.rsi_sell_threshold = int(rsi.get('sell_threshold'))
        self.rsi_period = int(rsi.get('period'))

        # Load MACD configuration
        macd = config.get('macd', {})
        self.macd_short_window = int(macd.get('short_window'))
        self.macd_long_window = int(macd.get('long_window'))
        self.macd_signal_window = int(macd.get('signal_window'))

        # Load RSIMACD configuration
        rsimacd = config.get('rsimacd', {})
        self.rsimacd_buy_threshold = int(rsimacd.get('buy_threshold'))
        self.rsimacd_sell_threshold = int(rsimacd.get('sell_threshold'))
        self.rsimacd_period = int(rsimacd.get('period'))
        self.rsimacd_short_window = int(rsimacd.get('short_window'))
        self.rsimacd_long_window = int(rsimacd.get('long_window'))
        self.rsimacd_signal_window = int(rsimacd.get('signal_window'))

        # Print values for verification
        print(f"Analysis Period: {self.analysis_period}, Interval: {self.analysis_interval}, Initial Capital: {self.analysis_initial_capital}")
        print(f"Transaction Cost: {self.tx_cost}")
        print(f"RSI - Buy: {self.rsi_buy_threshold}, Sell: {self.rsi_sell_threshold}, Period: {self.rsi_period}")
        print(f"MACD - Short: {self.macd_short_window}, Long: {self.macd_long_window}, Signal: {self.macd_signal_window}")
