import pandas as pd

# Test the exact logic for port 8512
df = pd.DataFrame({
    'ph': [6.4, 6.5, 7.0, 8.5, 8.6],
    'tds': [150, 150, 150, 150, 150], 
    'turb': [3.0, 3.0, 3.0, 3.0, 3.0]
})

# Apply the exact conditions from dataset_dashboard.py
conditions = (
    ((df['ph'] < 6.5) | (df['ph'] > 8.5)) |
    (df['tds'] > 300) |
    (df['turb'] > 5)
)
df['safe_drinking'] = (~conditions).map({True: 'Safe', False: 'Unsafe'})

print('Port 8512 Logic Test Results:')
print(df)
safe_count = (df['safe_drinking'] == 'Safe').sum()
print(f'Safe samples: {safe_count}/5')
print(f'Accuracy: {safe_count/5*100:.1f}%')