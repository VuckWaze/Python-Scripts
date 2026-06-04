import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

sod_df = pd.read_csv('SODHist_20200101-20250723_OMXS30.csv', sep=';', thousands=' ', decimal='.')
eod_df = pd.read_csv('EODHist_20200723-20250723_OMXS30.csv', sep=';', thousands=' ', decimal='.')

sod_df['Date'] = pd.to_datetime(sod_df['Date'])
eod_df['Date'] = pd.to_datetime(eod_df['Date'])

sod_col = [col for col in sod_df.columns if col.lower() not in ['date']][0]
eod_col = [col for col in eod_df.columns if col.lower() not in ['date']][0]

sod_df.rename(columns={sod_col: 'SOD'}, inplace=True)
eod_df.rename(columns={eod_col: 'EOD'}, inplace=True)

sod_df['SOD'] = pd.to_numeric(sod_df['SOD'], errors='coerce')
eod_df['EOD'] = pd.to_numeric(eod_df['EOD'], errors='coerce')

sod_df = sod_df[['Date', 'SOD']]
eod_df = eod_df[['Date', 'EOD']]

df = pd.merge(sod_df, eod_df, on='Date')
df.sort_values('Date', inplace=True)
df['Prev_Close'] = df['EOD'].shift(1)
df = df.dropna(subset=['Prev_Close', 'SOD'])
df = df[df['Prev_Close'] > 0]
df = df[df['SOD'] > 0]
df['SOD'] = pd.to_numeric(df['SOD'], errors='coerce')
df['EOD'] = pd.to_numeric(df['EOD'], errors='coerce')
df['Prev_Close'] = pd.to_numeric(df['Prev_Close'], errors='coerce')


df['Gap_pct'] = (df['SOD'].values - df['Prev_Close'].values) / df['Prev_Close'].values
df['Intraday_return'] = (df['EOD'] - df['SOD']) / df['SOD']

df.replace([np.inf, -np.inf], np.nan, inplace=True)
df.dropna(subset=['Gap_pct', 'Intraday_return'], inplace=True)

gap_up_days = df[df['Gap_pct'] >= 0.005].copy()
gap_up_days['Trade_PnL'] = gap_up_days['Intraday_return']

win_rate = (gap_up_days['Trade_PnL'] > 0).mean()
avg_return = gap_up_days['Trade_PnL'].mean()
total_trades = len(gap_up_days)

if not gap_up_days.empty:
    cumulative_returns = (1 + gap_up_days['Trade_PnL']).cumprod()
    cumulative_returns.plot(title='OMXS30 Gap-Up Day Strategy Performance')
    plt.ylabel('Cumulative Return')
    plt.xlabel('Trade Index')
    plt.grid(True)
    plt.show()
else:
    print("No qualifying trades found.")

print(f"Total trades: {total_trades}")
print(f"Win rate: {win_rate:.2%}")
print(f"Average return per trade: {avg_return:.4%}")