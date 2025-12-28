"""
Mock GPIB Manager for Demo Mode
Simulates instrument connections and responses without requiring real hardware
"""

import random
from typing import Optional, List
from datetime import datetime
from app.models.instrument import InstrumentInfo
from app.models.calibration import CommandLogEntry
from app.services.file_storage import FileStorage
from app.services.instrument_library import InstrumentLibrary


class DemoGPIBManager:
    """Simulates GPIB operations for demo/testing purposes"""

    def __init__(self):
        self.calibrator: Optional[dict] = None
        self.dut: Optional[dict] = None
        self.command_log: List[dict] = []
        self.instrument_library = InstrumentLibrary()
        self.calibrator_model = None
        self.dut_model = None
        self.dut_type = None

        # Simulate internal state for demo
        self._calibrator_voltage = 0.0
        self._dut_voltage = 0.0
        self._dut_frequency = 0.0

    def list_resources(self) -> List[str]:
        """Return simulated GPIB resources"""
        return [
            "GPIB0::1::INSTR",    # Calibrator
            "GPIB0::22::INSTR",   # DUT
            "GPIB0::5::INSTR",    # Extra
        ]

    async def connect_instrument(self, address: str, instrument_type: str,
                                 model_key: str, role: str) -> InstrumentInfo:
        """
        Simulate instrument connection

        Args:
            address: GPIB address (simulated)
            instrument_type: "calibrators", "dmms", or "psus"
            model_key: "Fluke_5522A", "Keysight_34461A", etc.
            role: "calibrator" or "dut"
        """
        try:
            # Simulate connection delay
            await self._simulate_delay(0.2)

            # Simulate IDN response based on model
            idn_response = self._generate_idn_response(model_key)

            start_time = datetime.now()
            duration = int((datetime.now() - start_time).total_seconds()
                           * 1000) + random.randint(50, 150)

            log_entry = CommandLogEntry(
                timestamp=start_time.isoformat(),
                instrument=role,
                command="*IDN?",
                response=idn_response,
                duration_ms=duration,
                status='success'
            )
            self._add_log(log_entry)
            await FileStorage.save_command_log(log_entry)

            # Parse simulated IDN response
            parts = idn_response.split(',')
            model = parts[1].strip() if len(parts) > 1 else "Unknown"
            serial = parts[2].strip() if len(parts) > 2 else "Demo-000001"
            firmware = parts[3].strip() if len(parts) > 3 else "1.0.0"

            # Store connection info
            connection_info = InstrumentInfo(
                address=address,
                connected=True,
                model=model,
                serial_number=serial,
                firmware_version=firmware,
                instrument_type=instrument_type,
                model_key=model_key,
                last_response=idn_response
            )

            if role == 'calibrator':
                self.calibrator = connection_info.dict()
                self.calibrator_model = model_key
            else:
                self.dut = connection_info.dict()
                self.dut_model = model_key
                self.dut_type = instrument_type

            return connection_info
        except Exception as e:
            raise ValueError(f"Failed to connect to {address}: {str(e)}")

    async def send_command(self, role: str, command_name: str,
                           expect_response: bool = False, **kwargs) -> Optional[str]:
        """
        Simulate sending SCPI command

        Args:
            role: "calibrator" or "dut"
            command_name: "set_dc_voltage", "read", etc.
            expect_response: Wait for response?
            **kwargs: Command parameters
        """
        try:
            # Get the right model and instrument type
            if role == 'calibrator':
                instrument_type = "calibrators"
                model = self.calibrator_model
            else:
                instrument_type = self.dut_type
                model = self.dut_model

            # If model is not set, use a default
            if model is None:
                if role == 'calibrator':
                    model = "Fluke_5522A"
                else:
                    model = "Keysight_34461A"

            # Try to get SCPI command from library, but don't fail if not found
            scpi_command = None
            try:
                scpi_command = self.instrument_library.get_command(
                    instrument_type, model, command_name, **kwargs
                )
            except ValueError:
                # Command not in library, use command name as SCPI command
                scpi_command = command_name.upper()

            # Update internal state for SET commands
            if "set_dc_voltage" in command_name or "set_ac_voltage" in command_name:
                if 'value' in kwargs:
                    self._calibrator_voltage = float(kwargs['value'])
            elif "conf_dc_voltage" in command_name or "conf_ac_voltage" in command_name:
                # Configuration commands don't need to update state
                pass

            # Simulate command execution
            await self._simulate_delay(0.1)

            response = None
            if expect_response:
                response = self._generate_response(
                    role, command_name, scpi_command, **kwargs)

            start_time = datetime.now()
            duration = int((datetime.now() - start_time).total_seconds()
                           * 1000) + random.randint(50, 200)

            log_entry = CommandLogEntry(
                timestamp=start_time.isoformat(),
                instrument=role,
                command=scpi_command,
                response=response,
                duration_ms=duration,
                status='success'
            )
            self._add_log(log_entry)
            await FileStorage.save_command_log(log_entry)

            return response
        except Exception as e:
            raise ValueError(f"Command failed: {str(e)}")

    async def disconnect_all(self):
        """Simulate disconnect"""
        try:
            if self.calibrator:
                await self._simulate_delay(0.1)
                self.calibrator = None
                self.calibrator_model = None
            if self.dut:
                self.dut = None
                self.dut_model = None
                self.dut_type = None
        except Exception as e:
            print(f"Error during disconnect: {e}")

    def get_command_log(self, limit: int = 50) -> List[dict]:
        """Return command log"""
        return self.command_log[-limit:]

    # Helper methods

    def _generate_idn_response(self, model_key: str) -> str:
        """Generate simulated IDN response based on model"""
        responses = {
            "Fluke_5522A": "Fluke,5522A,1234567,1.2.3",
            "Fluke_8845A": "Fluke,8845A,1234568,2.1.0",
            "Keysight_34461A": "Agilent,34461A,MY12345678,A.02.14-02.40-02.14-00.49-02-01",
            "Keysight_34411A": "Agilent,34411A,MY87654321,A.01.12-02.14-01.12-00.35-01-01",
            "Keysight_E3631A": "Agilent,E3631A,CN12345678,A.02.03",
            "Agilent_N6705B": "Agilent,N6705B,MY99999999,A.02.07",
        }

        return responses.get(model_key, f"Manufacturer,{model_key},DemoSerial123,1.0.0")

    def _generate_response(self, role: str, command_name: str, scpi_command: str, **kwargs) -> str:
        """Generate simulated instrument response"""

        # Handle different command types
        if "VOLT" in scpi_command and "?" in scpi_command:
            # Read voltage - return realistic value with some noise
            if role == 'calibrator':
                base_value = kwargs.get('value', 5.0)
                self._calibrator_voltage = base_value
            else:
                base_value = self._calibrator_voltage

            # Add some measurement noise
            noise = random.gauss(0, 0.0001)
            value = base_value + noise
            return f"{value:.6E}"

        elif "FREQ" in scpi_command and "?" in scpi_command:
            # Read frequency
            base_freq = kwargs.get('frequency', 1000.0)
            self._dut_frequency = base_freq
            noise = random.gauss(0, 0.1)
            value = base_freq + noise
            return f"{value:.2f}"

        elif "*IDN?" in scpi_command:
            # Identity query
            return "SimulatedInstrument,Model,Serial,1.0"

        elif "*OPC?" in scpi_command:
            # Operation complete
            return "1"

        elif "MEAS" in scpi_command or "READ" in scpi_command or command_name == "read":
            # Generic measurement - return value based on calibrator output with realistic noise
            # Use the stored calibrator voltage as the base
            base_value = self._calibrator_voltage if self._calibrator_voltage > 0 else 5.0
            noise = random.gauss(0, 0.0001)
            value = base_value + noise
            return f"{value:.6E}"

        else:
            # Default response
            return "OK"

    async def _simulate_delay(self, seconds: float):
        """Simulate realistic communication delay"""
        import asyncio
        delay = seconds + random.gauss(0, 0.02)
        await asyncio.sleep(max(0, delay))

    def _add_log(self, entry: CommandLogEntry):
        """Add entry to command log"""
        self.command_log.append(entry.dict())
        if len(self.command_log) > 500:
            self.command_log = self.command_log[-500:]
