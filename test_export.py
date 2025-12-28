#!/usr/bin/env python3
"""Test export functionality"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_export():
    """Test PDF and Excel export"""
    print("=" * 60)
    print("TESTING EXPORT FUNCTIONALITY")
    print("=" * 60)
    
    # First, get a list of reports
    print("\n1. Getting list of reports...")
    try:
        response = requests.get(f"{BASE_URL}/api/results/reports?limit=10")
        if response.status_code != 200:
            print(f"   [FAIL] Failed to get reports: {response.status_code}")
            print(f"   Response: {response.text}")
            return
        
        reports_data = response.json()
        reports = reports_data.get('reports', [])
        
        if not reports:
            print("   [WARN] No reports found. Run a calibration test first.")
            return
        
        report_id = reports[0].get('report_id')
        print(f"   [OK] Found {len(reports)} report(s)")
        print(f"   Using report: {report_id}")
        
    except Exception as e:
        print(f"   [FAIL] Error getting reports: {e}")
        return
    
    # Test Excel export
    print("\n2. Testing Excel export...")
    try:
        response = requests.get(f"{BASE_URL}/api/results/reports/{report_id}/export/excel")
        if response.status_code == 200:
            content_length = len(response.content)
            print(f"   [OK] Excel export successful! Size: {content_length} bytes")
            
            # Save to file for verification
            with open(f"test_export_{report_id}.xlsx", "wb") as f:
                f.write(response.content)
            print(f"   [OK] Saved to: test_export_{report_id}.xlsx")
        else:
            print(f"   [FAIL] Excel export failed: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error detail: {error_data.get('detail', 'Unknown error')}")
            except:
                print(f"   Response: {response.text[:500]}")
    except Exception as e:
        print(f"   [FAIL] Excel export error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test PDF export
    print("\n3. Testing PDF export...")
    try:
        response = requests.get(f"{BASE_URL}/api/results/reports/{report_id}/export/pdf")
        if response.status_code == 200:
            content_length = len(response.content)
            print(f"   [OK] PDF export successful! Size: {content_length} bytes")
            
            # Save to file for verification
            with open(f"test_export_{report_id}.pdf", "wb") as f:
                f.write(response.content)
            print(f"   [OK] Saved to: test_export_{report_id}.pdf")
        else:
            print(f"   [FAIL] PDF export failed: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error detail: {error_data.get('detail', 'Unknown error')}")
            except:
                print(f"   Response: {response.text[:500]}")
    except Exception as e:
        print(f"   [FAIL] PDF export error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("EXPORT TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    test_export()

