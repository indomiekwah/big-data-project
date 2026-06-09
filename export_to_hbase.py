import happybase
import json

# Connect to HBase
connection = happybase.Connection('localhost', port=9090)
table = connection.table('sentiment_results')

# Data dari Hive queries (bisa di-hardcode atau baca dari CSV export)
results = {
    'sentiment_distribution': {
        'positive': 45,
        'negative': 30,
        'neutral': 25
    },
    'top_words': [
        {'word': 'excellent', 'score': 1, 'frequency': 120},
        {'word': 'terrible', 'score': -1, 'frequency': 95}
    ]
}

# Insert ke HBase
table.put(b'row1', {b'analysis:distribution': json.dumps(results['sentiment_distribution']).encode()})
table.put(b'row1', {b'analysis:top_words': json.dumps(results['top_words']).encode()})

connection.close()
print("Data exported to HBase successfully!")