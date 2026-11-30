"""Support for Olarm fence energizer switches.

A Nemtek / Merlin Stealth fence energizer reports its fence sections under
``deviceFence``. Olarm exposes one control for the whole energizer through the
``fence-on`` / ``fence-off`` action commands (``actionNum`` 0) — the area and
zone commands are refused for an energizer-only device:

    API Error 400 (Area and zone commands are not available for an
    energizer-only device. Use fence control.)

So this platform creates one switch per energizer rather than per section. The
resulting state is reported per section as ``deviceFence.zones[i]["off"]``,
where 0 means that section is energised; the switch is on when every reported
section is energised, and the per-section detail is exposed as an attribute.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import OlarmDataUpdateCoordinator
from .entity import OlarmEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add fence switches for a config entry."""

    # get coordinator
    coordinator = config_entry.runtime_data.coordinator

    # init switches
    switches: list[OlarmFenceSwitch] = []
    load_fence_switches(coordinator, config_entry, switches)

    _LOGGER.debug("Switch: adding %d entities", len(switches))
    async_add_entities(switches)


def load_fence_switches(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    switches: list[OlarmFenceSwitch],
) -> None:
    """Load a switch for the fence energizer, if this device has one."""

    if not _fence_zones(coordinator):
        return

    device_id = config_entry.data["device_id"]
    switches.append(OlarmFenceSwitch(coordinator, device_id))


def _fence_zones(coordinator: OlarmDataUpdateCoordinator) -> list[dict[str, Any]]:
    """Return the fence section list, defensively.

    Olarm can report fewer sections than it did at setup, so callers must not
    assume a fixed count.
    """
    if coordinator.data is None:
        return []
    fence = coordinator.data.device_fence or {}
    return [zone for zone in (fence.get("zones") or []) if isinstance(zone, dict)]


class OlarmFenceSwitch(OlarmEntity, SwitchEntity):
    """Switch that energises or de-energises an electric fence energizer."""

    _attr_icon = "mdi:fence"
    _attr_name = "Electric Fence"

    def __init__(
        self,
        coordinator: OlarmDataUpdateCoordinator,
        device_id: str,
    ) -> None:
        """Initialize the fence switch."""
        super().__init__(coordinator, device_id)

        self._attr_unique_id = f"{device_id}.fence"
        self._attr_is_on = self._fence_on()
        self._attr_extra_state_attributes = self._fence_attributes()

    def _fence_on(self) -> bool:
        """Return True when every reported fence section is energised."""
        zones = _fence_zones(self.coordinator)
        return bool(zones) and all(zone.get("off") == 0 for zone in zones)

    def _fence_attributes(self) -> dict[str, Any]:
        """Return the per-section and gate detail as state attributes."""
        fence = (
            (self.coordinator.data.device_fence or {}) if self.coordinator.data else {}
        )

        return {
            "zones": [
                {
                    "name": zone.get("name"),
                    "energized": zone.get("off") == 0,
                    "alarm": zone.get("alarm") == 1,
                    "voltage_bad": zone.get("voltBad") == 1,
                }
                for zone in _fence_zones(self.coordinator)
            ],
            "gates": [
                {
                    "name": gate.get("name"),
                    "alarm_or_open": gate.get("alarmOrOpen") == 1,
                }
                for gate in (fence.get("gates") or [])
                if isinstance(gate, dict)
            ],
            "fence_power_ac": fence.get("powerAC"),
        }

    @property
    def available(self) -> bool:
        """Return True while the energizer reports fence sections."""
        return super().available and bool(_fence_zones(self.coordinator))

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self._attr_is_on = self._fence_on()
        self._attr_extra_state_attributes = self._fence_attributes()
        self.async_write_ha_state()

    async def _async_send_command(self, command: str) -> None:
        """Send a fence action and update optimistically until MQTT confirms."""
        _LOGGER.debug(
            "Switch: sending command (name=%s, command=%s)", self._attr_name, command
        )

        await self.coordinator.send_command(command, self.device_id, 0)

        self._attr_is_on = command == "device_fence_on"
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Energise the fence."""
        await self._async_send_command("device_fence_on")

    async def async_turn_off(self, **kwargs: Any) -> None:
        """De-energise the fence."""
        await self._async_send_command("device_fence_off")
