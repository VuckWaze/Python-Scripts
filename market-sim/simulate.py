import numpy as np
import matplotlib.pyplot as plt
import datetime as dt # for timestamping files

# Monte Carlo Simulation for Controlled Chaos Speculation
# This script simulates a trading strategy based on a controlled chaos approach,
# where trades are made based on a fixed win rate and average returns.

# Assume 5-10 trades per day 

# Parameters
# n_simulations = 1000 

n_days = 240  # Simulate for 240 working days
n_trades_per_day = 5  # Average 5 trades per day
n_simulations = n_days * n_trades_per_day  # Total number of trades in the simulation
win_rate = 0.33
avg_win = 0.07  # 7% gain on winners
avg_loss = -0.025  # 2.5% loss on losers
initial_capital = 7_000
position_size_pct = 1.0 # fraction of capital per trade

# Simulate outcomes
def simulate_trades():
    capital = initial_capital
    equity_curve = [capital]

    for _ in range(n_simulations):
        bet = capital * position_size_pct
        if np.random.rand() < win_rate:
            pnl = bet * avg_win
        else:
            pnl = bet * avg_loss
        capital += pnl
        equity_curve.append(capital)

    return equity_curve

# Run simulation
n_runs = 50
results = [simulate_trades() for _ in range(n_runs)]

# Plot
plt.figure(figsize=(12, 6))
for result in results:
    plt.plot(result, alpha=0.3)
plt.title("Monte Carlo Simulation: Controlled Chaos Speculation")
plt.xlabel("Trades")
plt.ylabel("Portfolio Value (SEK)")
plt.gca().get_yaxis().set_major_formatter(
    plt.FuncFormatter(lambda x, _: f"{int(x):,}".replace(",", " "))
)
plt.axhline(y=initial_capital, color='black', linestyle='--', linewidth=1)
plt.grid(True)
plt.xlim(0, n_simulations)
# plt.show()

# Save figures at different zoom levels with parameters in the filename
plt.savefig(f'CC-MC_Sim_-_n={n_simulations}_wr={win_rate}_aw={avg_win}_al={avg_loss}_ps={100*position_size_pct:.0f}%_{dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.png', dpi=300, bbox_inches='tight')
plt.ylim(0, 1e8)
plt.savefig(f'CC-MC_Sim_1e8_-_n={n_simulations}_wr={win_rate}_aw={avg_win}_al={avg_loss}_ps={100*position_size_pct:.0f}%_{dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.png', dpi=300, bbox_inches='tight')
plt.ylim(0, 1e6)
plt.savefig(f'CC-MC_Sim_1e6_-_n={n_simulations}_wr={win_rate}_aw={avg_win}_al={avg_loss}_ps={100*position_size_pct:.0f}%_{dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.png', dpi=300, bbox_inches='tight')
plt.ylim(0, 1e5)
plt.savefig(f'CC-MC_Sim_1e5_-_n={n_simulations}_wr={win_rate}_aw={avg_win}_al={avg_loss}_ps={100*position_size_pct:.0f}%_{dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.png', dpi=300, bbox_inches='tight')
plt.ylim(0, 1e4)
plt.savefig(f'CC-MC_Sim_1e4_-_n={n_simulations}_wr={win_rate}_aw={avg_win}_al={avg_loss}_ps={100*position_size_pct:.0f}%_{dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.png', dpi=300, bbox_inches='tight')

# DONE 