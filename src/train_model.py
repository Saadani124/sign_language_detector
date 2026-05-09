import os
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from keras.models import Sequential
from keras.layers import Dense
from keras.utils import to_categorical
from keras.callbacks import EarlyStopping

path="data/raw"

#loading csv files
x=[]
y=[]

for file in os.listdir(path):
    if file.endswith('.csv'):
        filepath=os.path.join(path,file)
        data=pd.read_csv(filepath,header=None)

        features=data.iloc[:,:-1].values
        labels=data.iloc[:,-1].values

        x.append(features)
        y.append(labels)

if len(x) == 0:
    print("Error: No data found in data/raw. Please run collect_data.py first.")
    exit(1)

x=np.vstack(x)
y=np.hstack(y)

print("data shape",x.shape)
print("label shape",y.shape)

#1. encode labels (text -> numbers)

# Original labels
#y = ['fist', 'peace_sign', 'thumbs_up', 'fist', 'peace_sign']

encode=LabelEncoder()
y_encode = encode.fit_transform(y)
# Output: [0 1 2 0 1]

#2. numbers -> one_hot(vector)
y_cat= to_categorical(y_encode)
#Output:
# [[1. 0. 0.]  ← fist
#  [0. 1. 0.]  ← peace_sign
#  [0. 0. 1.]  ← thumbs_up
#  [1. 0. 0.]  ← fist
#  [0. 1. 0.]] ← peace_sign



# Normalize features (VERY IMPORTANT for stability)
#improve accuracy / stabilizes training / helps mirrored data
scaler = StandardScaler()
x = scaler.fit_transform(x)

os.makedirs("models",exist_ok=True)
joblib.dump(scaler,"models/scaler.pkl")



#train-test
x_train, x_test, y_train, y_test = train_test_split(
    x, y_cat, test_size=0.2, random_state=42, shuffle=True
)

#build model
model = Sequential([
    Dense(128, activation='relu', input_shape=(x.shape[1],)),
    Dense(64, activation='relu'),
    Dense(y_cat.shape[1], activation='softmax')
])

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

#early stopping (prevents overfitting)
#stops traing when it stops improving
early_stop = EarlyStopping(monitor='val_loss', 
                           patience=5, 
                           restore_best_weights=True)

#train model
model.fit(
    x_train, y_train,
    epochs=50,
    batch_size=32,
    validation_data=(x_test, y_test),
    callbacks=[early_stop]
)

#save model and label encoder
os.makedirs("models", exist_ok=True)
model.save("models/gesture_model.h5")

np.save("models/labels.npy", encode.classes_)
print("✅ Model and labels saved in /models")
