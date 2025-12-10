import requests
import json
import pandas as pd
endpoint = 'http://localhost:8080/enose_meat'
#data yang dikirim
x_new = [
    [22.75,41.50,29.72,14.83,49.38,11.23,2.23,31.92,14.58,34.6]
]

input_json = json.dumps({"data": x_new})

# Set the content type
headers = {'Content-Type':'application/json'}

predictions = requests.post(endpoint, input_json, headers = headers)
if predictions.ok:
    hasil = predictions.json()
    df_hasil = pd.DataFrame.from_dict(hasil,   orient="index")
    print('Tabel hasil:')
    print(df_hasil)
    df_hasil.to_excel('hasil_prediksi_endpoint.xlsx')
else:
    print('gagal')
