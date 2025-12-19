import numpy as np
import requests


STREAM_NAME = "EEG"
COLUMNS = ["AF3", "F7", "F3", "FC5", "T7", "P7", "O1", "O2", "P8", "T8", "FC6", "F4", "F8", "AF4"]
BATCH_SIZE = 512
# TODO: Check API contract
MODEL_ENDPOINT = "http://localhost:8080/inference"

def get_brain_age(reads):
    reads = np.array(reads).transpose()
    data = { col: read.tolist() for col, read in zip(COLUMNS, reads)}
    # TODO: define what happens when this request fails
    response = requests.post(MODEL_ENDPOINT, json=data)
    result = response.json()

    return result
