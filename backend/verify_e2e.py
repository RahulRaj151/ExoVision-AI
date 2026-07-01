import requests
import os
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"
FILE_PATH = "../sample_kepler_lightcurve.csv"

def run_e2e_test():
    print("====================================================")
    print("STARTING E2E API INTEGRATION VERIFICATION")
    print("====================================================")
    
    # Check if sample file exists
    if not os.path.exists(FILE_PATH):
        print(f"Error: Sample file not found at {FILE_PATH}")
        return
        
    # 1. TEST FILE UPLOAD
    print("\n1. Testing File Upload...")
    upload_url = f"{BASE_URL}/upload/"
    with open(FILE_PATH, "rb") as f:
        files = {"file": (os.path.basename(FILE_PATH), f, "text/csv")}
        response = requests.post(upload_url, files=files)
        
    print(f"Upload Response Status Code: {response.status_code}")
    assert response.status_code == 201, f"Expected 201, got {response.status_code}"
    
    upload_data = response.json()
    file_id = upload_data.get("file_id")
    print(f"Uploaded successfully. Assigned File ID: {file_id}")
    print(f"Data Summary: {json.dumps(upload_data.get('summary'), indent=2)}")
    
    # 2. TEST PREDICT TRANSIT
    print("\n2. Testing Transit Prediction...")
    predict_url = f"{BASE_URL}/predict/"
    payload = {"file_id": file_id, "threshold": 0.5}
    response = requests.post(predict_url, json=payload)
    
    print(f"Prediction Response Status Code: {response.status_code}")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    pred_data = response.json()
    print("Transit Prediction Results:")
    print(f" - Mapped Label: {pred_data.get('label')}")
    print(f" - Confidence: {pred_data.get('confidence') * 100:.2f}%")
    print(f" - Orbital Period: {pred_data.get('orbital_period_days'):.4f} days")
    print(f" - Transit Depth: {pred_data.get('transit_depth_ppm'):.2f} ppm")
    print(f" - Transit Duration: {pred_data.get('transit_duration_hours'):.4f} hours")
    print(f" - Signal-to-Noise Ratio (SNR): {pred_data.get('snr'):.2f}")
    print(f" - Diagnostic Parameters: {json.dumps(pred_data.get('transit_fit_params'), indent=2)}")
    
    # 3. TEST GET PLOT POINTS
    print("\n3. Testing Get Plot Points...")
    plots_url = f"{BASE_URL}/plots/{file_id}"
    response = requests.get(plots_url)
    
    print(f"Plot Points Response Status Code: {response.status_code}")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    plot_data = response.json()
    print("Plot Series Verified:")
    print(f" - Raw points count: {len(plot_data.get('raw', {}).get('x', []))}")
    print(f" - Detrended points count: {len(plot_data.get('detrended', {}).get('x', []))}")
    print(f" - Folded points count: {len(plot_data.get('folded', {}).get('x', []))}")
    print(f" - Model fit points count: {len(plot_data.get('model_fit', {}).get('x', []))}")
    
    assert len(plot_data.get('raw', {}).get('x', [])) > 0
    assert len(plot_data.get('detrended', {}).get('x', [])) > 0
    assert len(plot_data.get('folded', {}).get('x', [])) > 0
    assert len(plot_data.get('model_fit', {}).get('x', [])) > 0
    
    # 4. TEST LIST HISTORY
    print("\n4. Testing List History...")
    history_url = f"{BASE_URL}/history/"
    response = requests.get(history_url)
    
    print(f"History Response Status Code: {response.status_code}")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    history_items = response.json()
    found = False
    for item in history_items:
        if item.get("id") == file_id:
            found = True
            print(f"Found item in History! Uploaded target: {item.get('filename')}")
            print(f"Saved Prediction label in history: {item.get('prediction', {}).get('label')}")
            break
    assert found, "Uploaded file not found in history logs."
    
    # 5. TEST DELETE HISTORY ITEM
    print("\n5. Testing Delete History Item...")
    delete_url = f"{BASE_URL}/history/{file_id}"
    response = requests.delete(delete_url)
    print(f"Delete Response Status Code: {response.status_code}")
    assert response.status_code == 204, f"Expected 204, got {response.status_code}"
    
    # Confirm deletion
    response = requests.get(history_url)
    history_items = response.json()
    found_after_delete = False
    for item in history_items:
        if item.get("id") == file_id:
            found_after_delete = True
            break
    assert not found_after_delete, "File ID was not deleted successfully from history."
    print("Delete verification complete. History item wiped correctly from database.")
    
    print("\n====================================================")
    print("SUCCESS: ALL E2E VERIFICATIONS PASSED SUCCESSFULLY!")
    print("====================================================")

if __name__ == '__main__':
    run_e2e_test()
