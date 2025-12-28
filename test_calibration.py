#!/usr/bin/env python3
"""Test calibration in demo mode"""

import requests
import json
import asyncio
from time import sleep

BASE_URL = "http://localhost:8000"


def test_demo_mode_status():
    """Check if demo mode is enabled"""
    response = requests.get(f"{BASE_URL}/api/status")
    print("API Status:", response.json())
    assert response.json()["demo_mode"] == True, "Demo mode should be enabled"
    print("[OK] Demo mode is enabled")


def test_connect_instruments():
    """Connect to calibrator and DUT"""
    print("\n--- Connecting Instruments ---")

    # Connect both instruments in one request
    connect_request = {
        "calibrator_address": "GPIB0::1::INSTR", 
        "calibrator_model": "Fluke_5522A",
        "dut_address": "GPIB0::22::INSTR",
        "dut_model": "Keysight_34461A",
        "dut_type": "dmm"
    }
    response = requests.post(
        f"{BASE_URL}/api/instruments/connect", json=connect_request)
    print(f"Instruments connection: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print("[OK] Instruments connected successfully")
        print(
            f"  Calibrator: {result['calibrator']['model']} ({result['calibrator']['serial_number']})")
        print(
            f"  DUT: {result['dut']['model']} ({result['dut']['serial_number']})")
    else:
        print(f"Error: {response.text}")
        assert response.status_code == 200, "Failed to connect instruments"


def test_semi_auto_calibration():
    """Run semi-automatic calibration test"""
    print("\n--- Running Semi-Auto Calibration ---")

    config = {
        "test_points": [1.0, 5.0, 10.0],  # Simple test points
        "signal_type": "DC_VOLTAGE",
        "frequency": 0,
        "samples_per_point": 3,
        "dut_accuracy": 0.01,
        "tolerance_percent": 2.0
    }

    response = requests.post(
        f"{BASE_URL}/api/calibration/semi-auto/start",
        json=config,
        params={"operator": "TestUser"}
    )

    print(f"Calibration response: {response.status_code}")

    if response.status_code == 200:
        report = response.json()
        print(f"\n[OK] Calibration completed successfully!")
        print(f"  Report ID: {report['report_id']}")
        print(f"  Points tested: {report['total_points']}")
        print(f"  Points passed: {report['points_passed']}")
        print(f"  Points failed: {report['points_failed']}")
        print(f"  Overall status: {report['overall_status']}")
        print(f"  Duration: {report['duration_seconds']:.2f} seconds")

        # Print detailed test results
        if 'test_points' in report:
            print("\n  Test Point Details:")
            for i, point in enumerate(report['test_points']):
                print(f"    Point {i+1}:")
                print(f"      Output voltage: {point['calibrator_output']} V")
                print(f"      Mean reading: {point['mean_reading']:.6E}")
                print(f"      Error: {point['error_percentage']:.3f}%")
                print(f"      Status: {point['pass_fail']}")

        return True
    else:
        print(f"[FAIL] Calibration failed: {response.text}")
        return False


def test_command_log():
    """Check command log"""
    print("\n--- Recent Commands ---")
    response = requests.get(f"{BASE_URL}/api/commands/recent?limit=10")
    commands = response.json()['commands']
    print(f"Total commands logged: {len(commands)}")

    if commands:
        for cmd in commands[-5:]:  # Show last 5
            print(
                f"  {cmd['instrument']}: {cmd['command']} -> {cmd['response']}")

    return len(commands) > 0


if __name__ == "__main__":
    print("=" * 60)
    print("CALIBRATION DEMO MODE TEST")
    print("=" * 60)

    try:
        # Test status
        test_demo_mode_status()

        # Connect instruments
        test_connect_instruments()

        # Wait a moment
        sleep(1)

        # Run calibration
        success = test_semi_auto_calibration()

        # Check command log
        test_command_log()

        if success:
            print("\n" + "=" * 60)
            print("[OK] ALL TESTS PASSED - CALIBRATION WORKS IN DEMO MODE!")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("[FAIL] CALIBRATION TEST FAILED")
            print("=" * 60)

    except Exception as e:
        print(f"\n[FAIL] Test error: {e}")
        import traceback
        traceback.print_exc()
