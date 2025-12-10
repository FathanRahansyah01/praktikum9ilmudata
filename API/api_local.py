# Using flask to make an api
# import necessary libraries and functions
from flask import Flask, jsonify, request
import time
import logging
from datetime import datetime
import joblib
from sklearn import preprocessing
from sklearn.preprocessing import MinMaxScaler
from sklearn.preprocessing import StandardScaler
import pandas as pd
import numpy as np
import os
import json

dir_path = os.path.dirname(os.path.realpath(__file__))
model_dir = os.path.abspath(os.path.join(dir_path, '..', 'model'))

model_meat_classification = os.path.join(model_dir, 'e-nose_meat_classification_model.sav')
global classifier
classifier_meat = joblib.load(model_meat_classification)
print(classifier_meat)

#model_meat_regression = model_dir+'/knn_e-nose_meat_regression_model.sav'
#global regressor
#regressor_meat = joblib.load(model_meat_regression)

scaler_meat = os.path.join(model_dir, 'scaler_meat.sav')
scaler_meat = joblib.load(scaler_meat)


def getLabel(x):
    if(x==1):
        res='excellent'
    elif(x==2):
        res='good'
    elif(x==3):
        res='acceptable'
    else:
        res='spoiled'
    return res

def sinkronisasi_tvc(kelas, tvc):
    if kelas=='excellent':
        if tvc > 3:
            tvc = 2.99
    elif kelas=='good':
        if tvc < 3 or tvc > 4:
            tvc = 3.99
    elif kelas=='acceptable':
        if tvc < 4 or tvc > 5:
            tvc = 4.99
    elif kelas == 'spoiled':
        if tvc < 5:
            tvc = 5.0
    return tvc

# creating a Flask app
app = Flask(__name__)
  
# on the terminal type: curl http://127.0.0.1:5000/
# returns hello world when we use GET.
# returns the data that we send when we use POST.
@app.route('/', methods = ['GET', 'POST'])
def home():
    if(request.method == 'GET'):
  
        data = "Welcome to electronic nose API"
        return jsonify({'data': data})
  
  
# A simple function to calculate the square of a number
# the number to be squared is sent in the URL when we use GET
# on the terminal type: curl http://127.0.0.1:5000 / home / 10
# this returns 100 (square of 10)
@app.route('/home/<int:num>', methods = ['GET'])
def disp(num):
    return jsonify({'data': num**2})
  

@app.route('/enose_meat', methods=['POST'])
def process_json():
    content_type = request.headers.get('Content-Type')
    print(content_type)
    if (content_type == 'application/json'):
        json_req = request.json
        data=[]
        for i in json_req['data']:
            data.append(i)
          
        #print(data)  
        df = pd.DataFrame(data, columns = ['MQ135', 'MQ136', 'MQ2','MQ3','MQ4','MQ5','MQ6','MQ8','MQ9','Temperature'])
        print(df)
        features = scaler_meat.transform(df)
        #print(features)
        hasil = pd.DataFrame(columns = ['class','TVC'])
        for feat in features:
            feat = np.array([feat])
            print(feat)
            #meat_class = getLabel(classifier_meat.predict(feat))
            meat_class = classifier_meat.predict(feat)
            #tvc = sinkronisasi_tvc(meat_class,regressor_meat.predict(feat))
            #tvc = tvc[0]
            #new_row = {'class':meat_class,'TVC':tvc}
            print(meat_class)
            new_row = {'class':meat_class[0]}
            #hasil = hasil.append(new_row,ignore_index=True)
            hasil = pd.concat([hasil, pd.DataFrame([new_row])], ignore_index=True) 
        #json_rep = {'class':meat_class,'tvc':tvc}
        json_rep = hasil.to_json(orient='index')
        print(json_rep)
        return json_rep
    else:
        return 'Content-Type not supported!'
  
# driver function
if __name__ == '__main__':
    # Run on the same port that the clients expect (8080)
    app.run(host='0.0.0.0', port=8080)
