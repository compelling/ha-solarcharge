"""Async API client for the SolarCharge cloud service."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

import aiohttp

from .const import BRANDING, DEFAULT_BASE_URL

_LOGGER = logging.getLogger(__name__)


@dataclass
class InverterSettings:
    """Buy/sell schedule settings from SolarCharge."""

    sell_from: int
    sell_to: int
    buy_from: int
    buy_to: int
    profile_name: str | None = None


@dataclass
class ChargerSettings:
    """EV charger schedule settings from SolarCharge."""

    from_hour: int
    to_hour: int
    amps: int
    voltage: int
    max_amps: int | None = None
    profile_name: str | None = None


@dataclass
class AggregatedMetrics:
    """Averaged 5-minute power metrics in kW and SoC fraction (0-1)."""

    solar: float
    export: float
    pack: float  # grid import
    usage: float  # house load
    soc: float | None = None


def _to_int(val: Any, default: int = 0) -> int:
    if val is None or val == "00":
        return default
    try:
        return int(str(val))
    except (ValueError, TypeError):
        return default


class SolarChargeApiClient:
    """Client for SolarCharge REST endpoints."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        plant_id: str,
        serial_num: str,
        charger_id: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
    ) -> None:
        self._session = session
        self._plant_id = plant_id
        self._serial_num = serial_num
        self._charger_id = charger_id or ""
        self._base_url = base_url.rstrip("/")

    async def get_inverter_settings(self) -> InverterSettings | None:
        """Fetch active buy/sell schedule windows."""
        params = {
            "plantId": self._plant_id,
            "serialNum": self._serial_num,
            "branding": BRANDING,
        }
        url = f"{self._base_url}/invertersettings"
        try:
            async with self._session.get(url, params=params, timeout=15) as resp:
                if resp.status != 200:
                    _LOGGER.error(
                        "SolarCharge API error fetching inverter settings (%s): %s - %s",
                        resp.url,
                        resp.status,
                        await resp.text(),
                    )
                    return None
                data = await resp.json(content_type=None)
                if not isinstance(data, dict):
                    return None
                return InverterSettings(
                    sell_from=_to_int(data.get("sellFrom")),
                    sell_to=_to_int(data.get("sellTo")),
                    buy_from=_to_int(data.get("buyFrom")),
                    buy_to=_to_int(data.get("buyTo")),
                    profile_name=data.get("profileName") or None,
                )
        except Exception as err:
            _LOGGER.error("Failed to fetch inverter settings: %s", err)
            return None

    async def set_inverter_settings(
        self, settings: InverterSettings, profile_name: str = "HomeAssistant"
    ) -> bool:
        """Report updated buy/sell settings back to SolarCharge."""
        url = f"{self._base_url}/invertersettings"
        payload = {
            "plantId": self._plant_id,
            "serialNum": self._serial_num,
            "branding": BRANDING,
            "profileName": profile_name,
            "sellFrom": f"{settings.sell_from:02d}",
            "sellTo": f"{settings.sell_to:02d}",
            "buyFrom": f"{settings.buy_from:02d}",
            "buyTo": f"{settings.buy_to:02d}",
        }
        try:
            async with self._session.post(url, json=payload, timeout=15) as resp:
                if resp.status != 200:
                    _LOGGER.error(
                        "SolarCharge API error updating inverter settings (%s): %s - %s",
                        resp.url,
                        resp.status,
                        await resp.text(),
                    )
                    return False
                return True
        except Exception as err:
            _LOGGER.error("Failed to update inverter settings: %s", err)
            return False

    async def get_charger_settings(self) -> ChargerSettings | None:
        """Fetch EV charger schedule and target amperage."""
        if not self._charger_id:
            return None
        params = {
            "chargerId": self._charger_id,
            "serialNum": self._serial_num,
            "branding": BRANDING,
        }
        url = f"{self._base_url}/chargersettings"
        try:
            async with self._session.get(url, params=params, timeout=15) as resp:
                if resp.status != 200:
                    _LOGGER.error(
                        "SolarCharge API error fetching charger settings (%s): %s - %s",
                        resp.url,
                        resp.status,
                        await resp.text(),
                    )
                    return None
                data = await resp.json(content_type=None)
                if not isinstance(data, dict):
                    return None
                max_amps = _to_int(data.get("maxAmps"))
                return ChargerSettings(
                    from_hour=_to_int(data.get("from")),
                    to_hour=_to_int(data.get("to")),
                    amps=_to_int(data.get("amps")),
                    voltage=_to_int(data.get("voltage"), default=230) or 230,
                    max_amps=max_amps if max_amps > 0 else None,
                    profile_name=data.get("profileName") or None,
                )
        except Exception as err:
            _LOGGER.error("Failed to fetch charger settings: %s", err)
            return None

    async def upload_metrics(
        self, metrics: AggregatedMetrics, start_time: str, end_time: str, now: datetime
    ) -> bool:
        """Upload 5-minute averaged telemetry to SolarCharge."""
        url = f"{self._base_url}/inverterdata"
        start_h, start_m = map(int, start_time.split(":"))
        end_h, end_m = map(int, end_time.split(":"))

        sample_date = now
        if (end_h * 60 + end_m) < (start_h * 60 + start_m):
            sample_date = now - timedelta(days=1)

        payload = {
            "plantId": self._plant_id,
            "serialNum": self._serial_num,
            "branding": BRANDING,
            "date": sample_date.strftime("%Y-%m-%d"),
            "start": start_time,
            "end": end_time,
            "solar": metrics.solar,
            "usage": metrics.usage,
            "export": metrics.export,
            "pack": metrics.pack,
            "soc": round((metrics.soc or 0.0) * 100),
        }
        try:
            async with self._session.post(url, json=payload, timeout=15) as resp:
                if resp.status != 200:
                    _LOGGER.error(
                        "SolarCharge API error uploading metrics (%s): %s - %s",
                        resp.url,
                        resp.status,
                        await resp.text(),
                    )
                    return False
                _LOGGER.debug("Uploaded 5-minute metrics to SolarCharge: %s", payload)
                return True
        except Exception as err:
            _LOGGER.error("Failed to upload metrics: %s", err)
            return False
