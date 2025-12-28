# ===== app/main.py (UPDATED WITH MANUAL MODE AND DEMO MODE) =====

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from app.config import settings
from app.services.gpib_manager import GPIBManager
from app.services.demo_gpib_manager import DemoGPIBManager
from app.services.calibration_service import CalibrationService
from app.services.file_storage import FileStorage
from app.services.instrument_library import InstrumentLibrary
from app.services.export_service import ISO17025ExcelExportService, ISO17025PDFExportService
from app.models.instrument import ConnectionRequest, ConnectionResponse
from app.models.calibration import (
    TestConfig, CalibrationReport, TestPointResult,
    ManualCommandRequest, ManualCommandResponse
)

app = FastAPI(title=settings.APP_NAME, version=settings.VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Demo mode state (can be toggled at runtime)
demo_mode_enabled = settings.DEMO_MODE

# Use demo manager if demo mode is enabled, otherwise use real GPIB


def get_gpib_manager():
    if demo_mode_enabled:
        return DemoGPIBManager()
    else:
        return GPIBManager()


gpib_manager = get_gpib_manager()
calibration_service = CalibrationService(gpib_manager)
instrument_library = InstrumentLibrary()


@app.get("/")
async def root():
    return {
        "application": settings.APP_NAME,
        "version": settings.VERSION,
        "demo_mode": demo_mode_enabled
    }


@app.get("/api/status")
async def get_status():
    """Get current application status including demo mode"""
    return {
        "demo_mode": demo_mode_enabled,
        "application": settings.APP_NAME,
        "version": settings.VERSION
    }


@app.post("/api/demo/toggle")
async def toggle_demo_mode():
    """Toggle demo mode on/off"""
    global demo_mode_enabled, gpib_manager, calibration_service

    demo_mode_enabled = not demo_mode_enabled
    gpib_manager = get_gpib_manager()
    calibration_service = CalibrationService(gpib_manager)

    return {
        "demo_mode": demo_mode_enabled,
        "message": f"Demo mode is now {'ENABLED' if demo_mode_enabled else 'DISABLED'}"
    }


@app.post("/api/demo/set")
async def set_demo_mode(enabled: bool):
    """Set demo mode to a specific state"""
    global demo_mode_enabled, gpib_manager, calibration_service

    demo_mode_enabled = enabled
    gpib_manager = get_gpib_manager()
    calibration_service = CalibrationService(gpib_manager)

    return {
        "demo_mode": demo_mode_enabled,
        "message": f"Demo mode is now {'ENABLED' if demo_mode_enabled else 'DISABLED'}"
    }


@app.get("/api/instruments/available")
async def list_available_instruments():
    """List all supported instruments from JSON config"""
    try:
        return {
            "calibrators": instrument_library.list_instruments("calibrators"),
            "dmms": instrument_library.list_instruments("dmms"),
            "psus": instrument_library.list_instruments("psus")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/instruments/connect", response_model=ConnectionResponse)
async def connect_instruments(request: ConnectionRequest):
    """Connect with user-selected instrument models"""
    try:
        dut_instrument_type = request.dut_type + "s"

        cal_info = await gpib_manager.connect_instrument(
            request.calibrator_address,
            "calibrators",
            request.calibrator_model,
            "calibrator"
        )

        dut_info = await gpib_manager.connect_instrument(
            request.dut_address,
            dut_instrument_type,
            request.dut_model,
            "dut"
        )

        return ConnectionResponse(
            success=True,
            calibrator=cal_info,
            dut=dut_info,
            message="Instruments connected successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/instruments/disconnect")
async def disconnect_instruments():
    try:
        await gpib_manager.disconnect_all()
        return {"success": True, "message": "Instruments disconnected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/instruments/resources")
async def list_resources():
    try:
        resources = gpib_manager.list_resources()
        return {"resources": resources}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# NEW: Manual command endpoint


@app.post("/api/manual/command", response_model=ManualCommandResponse)
async def send_manual_command(request: ManualCommandRequest):
    """
    Send a single command to calibrator or DUT
    Used for manual mode

    Example:
    {
      "instrument": "calibrator",
      "command_name": "set_dc_voltage",
      "parameters": {"value": 10.0},
      "expect_response": false
    }
    """
    try:
        from datetime import datetime
        start_time = datetime.now()

        # Send command
        response = await gpib_manager.send_command(
            request.instrument,
            request.command_name,
            expect_response=request.expect_response,
            **request.parameters
        )

        duration = int((datetime.now() - start_time).total_seconds() * 1000)

        # Get the actual SCPI command that was sent
        if request.instrument == 'calibrator':
            instrument_type = "calibrators"
            model = gpib_manager.calibrator_model
        else:
            instrument_type = gpib_manager.dut_type
            model = gpib_manager.dut_model

        scpi_command = instrument_library.get_command(
            instrument_type,
            model,
            request.command_name,
            **request.parameters
        )

        return ManualCommandResponse(
            success=True,
            command_sent=scpi_command,
            response=response,
            duration_ms=duration,
            message=f"Command sent to {request.instrument}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# NEW: Single point test endpoint


@app.post("/api/calibration/single-point", response_model=TestPointResult)
async def run_single_point(value: float, config: TestConfig, operator: str = "Admin"):
    """
    Run calibration for ONE test point only
    Used for manual step-by-step testing

    Works in both demo mode (simulated) and production mode (real hardware)
    """
    try:
        result = await calibration_service.run_single_point_test(value, config, operator)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/calibration/semi-auto/start", response_model=CalibrationReport)
async def start_semi_auto_test(config: TestConfig, operator: str = "Admin"):
    """
    Run COMPLETE semi-automatic test
    Tests each point ONE AT A TIME automatically

    Works in both demo mode (simulated) and production mode (real hardware)
    """
    try:
        report = await calibration_service.run_semi_auto_test(config, operator)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/results/reports")
async def get_all_reports(limit: int = 100):
    try:
        reports = await FileStorage.list_reports(limit)
        return {"reports": reports}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/results/reports/{report_id}", response_model=CalibrationReport)
async def get_report(report_id: str):
    try:
        report = await FileStorage.load_report(report_id)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        return report
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/results/reports/{report_id}")
async def delete_report(report_id: str):
    try:
        success = await FileStorage.delete_report(report_id)
        if not success:
            raise HTTPException(status_code=404, detail="Report not found")
        return {"success": True, "message": "Report deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/results/reports/export/excel")
async def export_report_excel_direct(report: CalibrationReport):
    """Export calibration report as Excel file directly from report data"""
    try:
        excel_data = ISO17025ExcelExportService.export_to_excel(report)
        
        return Response(
            content=excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={report.report_id}_calibration_datasheet.xlsx"
            }
        )
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"Excel export error: {error_detail}")
        raise HTTPException(status_code=500, detail=f"Excel export failed: {str(e)}")


@app.get("/api/results/reports/{report_id}/export/excel")
async def export_report_excel(report_id: str):
    """Export calibration report as Excel file (ISO/IEC 17025:2017 compliant)"""
    try:
        report = await FileStorage.load_report(report_id)
        if not report:
            raise HTTPException(status_code=404, detail=f"Report {report_id} not found. It may not have been saved yet.")
        
        excel_data = ISO17025ExcelExportService.export_to_excel(report)
        
        return Response(
            content=excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={report_id}_calibration_datasheet.xlsx"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"Excel export error: {error_detail}")
        raise HTTPException(status_code=500, detail=f"Excel export failed: {str(e)}")


@app.post("/api/results/reports/export/pdf")
async def export_report_pdf_direct(report: CalibrationReport):
    """Export calibration report as PDF file directly from report data"""
    try:
        pdf_data = ISO17025PDFExportService.export_to_pdf(report)
        
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={report.report_id}_calibration_datasheet.pdf"
            }
        )
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"PDF export error: {error_detail}")
        raise HTTPException(status_code=500, detail=f"PDF export failed: {str(e)}")


@app.get("/api/results/reports/{report_id}/export/pdf")
async def export_report_pdf(report_id: str):
    """Export calibration report as PDF file (ISO/IEC 17025:2017 compliant)"""
    try:
        report = await FileStorage.load_report(report_id)
        if not report:
            raise HTTPException(status_code=404, detail=f"Report {report_id} not found. It may not have been saved yet.")
        
        pdf_data = ISO17025PDFExportService.export_to_pdf(report)
        
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={report_id}_calibration_datasheet.pdf"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"PDF export error: {error_detail}")
        raise HTTPException(status_code=500, detail=f"PDF export failed: {str(e)}")


@app.get("/api/commands/recent")
async def get_recent_commands(limit: int = 50):
    try:
        commands = gpib_manager.get_command_log(limit)
        return {"commands": commands}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
