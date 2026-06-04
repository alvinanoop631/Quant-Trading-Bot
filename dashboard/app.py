from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
import json
from tradingbot import run_backtest  
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Required for flash messages

# Path to your configuration file
CONFIG_FILE_PATH = "config/config.json"

def load_config():
    if not os.path.exists(CONFIG_FILE_PATH):
        # If the file doesn't exist, create an empty config structure
        return {
            "analysis": {},
            "transaction": {},
            "rsi": {},
            "macd": {},
            "rsimacd": {}
        }
    with open(CONFIG_FILE_PATH, "r") as f:
        return json.load(f)

def save_config(config):
    with open(CONFIG_FILE_PATH, "w") as f:
        json.dump(config, f, indent=4)
        
# Index page with navigation links
@app.route('/')
def index():
    return render_template('index.html')

# Page to update config.json
@app.route('/config_ui', methods=['GET', 'POST'])
def config_ui():
    config = load_config()
    if request.method == "POST":
        # Update analysis settings
        config["analysis"] = {
            "period": request.form.get("analysis_period"),
            "interval": request.form.get("analysis_interval"),
            "initial_capital": request.form.get("analysis_initial_capital")
        }
        # Update transaction cost
        config["transaction"] = {
            "cost": request.form.get("tx_cost")
        }
        # Update RSI settings
        config["rsi"] = {
            "buy_threshold": request.form.get("rsi_buy_threshold"),
            "sell_threshold": request.form.get("rsi_sell_threshold"),
            "period": request.form.get("rsi_period")
        }
        # Update MACD settings
        config["macd"] = {
            "short_window": request.form.get("macd_short_window"),
            "long_window": request.form.get("macd_long_window"),
            "signal_window": request.form.get("macd_signal_window")
        }
        # Update RSIMACD settings
        config["rsimacd"] = {
            "buy_threshold": request.form.get("rsimacd_buy_threshold"),
            "sell_threshold": request.form.get("rsimacd_sell_threshold"),
            "period": request.form.get("rsimacd_period"),
            "short_window": request.form.get("rsimacd_short_window"),
            "long_window": request.form.get("rsimacd_long_window"),
            "signal_window": request.form.get("rsimacd_signal_window")
        }
        save_config(config)
        flash("Configuration updated successfully!")
        return redirect(url_for("config_ui"))
    return render_template("config_ui.html", config=config)

# Page to run backtest
@app.route('/run-backtest', methods=['GET', 'POST'])
def run_backtest_route():
    result = None
    if request.method == 'POST':
        ticker = request.form.get('ticker')
        selected_method = request.form.get('selected_method')
        if ticker and selected_method:
            try:
                # Call the backtest function
                result = run_backtest(ticker, selected_method)
                flash('Backtest completed successfully!', 'success')
            except Exception as e:
                flash(f'Error running backtest: {e}', 'danger')
        else:
            flash('Please provide both ticker and selected method', 'warning')
    return render_template('run_backtest.html', result=result)

@app.route('/history')
def history():
    return render_template('history.html')

@app.route('/run_log.csv')
def serve_run_log():
    return send_from_directory('output', 'run_log.csv', mimetype='text/csv')

if __name__ == '__main__':
    app.run(debug=True)
