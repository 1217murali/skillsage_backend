import requests
res = requests.post('http://127.0.0.1:8000/predict_eapcet/', json={'rank': 15000, 'category': 'OC', 'gender': 'M'})
print([c['estimated_cutoff_2026'] for c in res.json().get('predictions', [])])
