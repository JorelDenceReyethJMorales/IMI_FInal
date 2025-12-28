import requests
import json
import traceback

BASE_URL = "http://localhost:8000"

try:
    # Test connect instruments
    connect_request = {
        "calibrator_address": "GPIB0::1::INSTR",
        "calibrator_model": "Fluke_5522A",
        "dut_address": "GPIB0::22::INSTR",
        "dut_model": "Keysight_34461A",
        "dut_type": "dmm"
    }
    print("Connecting instruments...")
    response = requests.post(
        f"{BASE_URL}/api/instruments/connect", json=connect_request)
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
    else:
        print("✓ Instruments connected")

    # Test semi-auto calibration
    print("\nStarting calibration...")
    config = {
        "test_points": [1.0, 5.0],
        "signal_type": "DC_VOLTAGE",
        "frequency": 0,
        "samples_per_point": 2,
        "dut_accuracy": 0.01,
        "tolerance_percent": 2.0
    }
    response = requests.post(
        f"{BASE_URL}/api/calibration/semi-auto/start",
        json=config,
        params={"operator": "TestUser"}
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        report = response.json()
        print("✓ Calibration succeeded!")
        print(f"  Report ID: {report.get('report_id')}")
        print(f"  Points tested: {report.get('total_points')}")
        print(f"  Points passed: {report.get('points_passed')}")
        print(f"  Points failed: {report.get('points_failed')}")
    else:
        print(f"✗ Calibration failed!")
        print(f"Error:\n{response.text[:2000]}")
except Exception as e:
    print(f"Exception: {e}")
    traceback.print_exc()
