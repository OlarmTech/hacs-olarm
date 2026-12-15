"""Support for Olarm buttons.

Buttons are used to control PGMs, zones (bypass/unbypass), utility keys,
LINK outputs/relays, MAX outputs, and Olarm ONE HUB and node IOs.
"""

from __future__ import annotations

from collections.abc import Callable, Coroutine
from dataclasses import dataclass
import logging
from typing import Any

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.components.persistent_notification import async_create
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import OlarmDataUpdateCoordinator
from .entity import OlarmEntity

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class OlarmButtonEntityDescription(ButtonEntityDescription):
    """Describes an Olarm button entity."""

    press_fn: Callable[
        [OlarmDataUpdateCoordinator, str, int, str | None],
        Coroutine[Any, Any, dict[str, Any]],
    ]
    name_fn: Callable[[int, str, str | None], str]
    unique_id_fn: Callable[[str, int, str | None], str]


# Button type descriptions
BUTTON_DESCRIPTIONS: dict[str, OlarmButtonEntityDescription] = {
    "zone_bypass": OlarmButtonEntityDescription(
        key="zone_bypass",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_zone_bypass", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"Zone {index + 1:03} Bypass - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.zone_bypass.{index}",
    ),
    "zone_unbypass": OlarmButtonEntityDescription(
        key="zone_unbypass",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_zone_unbypass", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"Zone {index + 1:03} Unbypass - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.zone_unbypass.{index}",
    ),
    "pgm_open": OlarmButtonEntityDescription(
        key="pgm_open",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_pgm_open", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"PGM {index + 1:02} Open - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.pgm_open.{index}",
    ),
    "pgm_close": OlarmButtonEntityDescription(
        key="pgm_close",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_pgm_close", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"PGM {index + 1:02} Close - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.pgm_close.{index}",
    ),
    "pgm_pulse": OlarmButtonEntityDescription(
        key="pgm_pulse",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_pgm_pulse", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"PGM {index + 1:02} Pulse - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.pgm_pulse.{index}",
    ),
    "ukey": OlarmButtonEntityDescription(
        key="ukey",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_ukey_activate", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"Utility Key {index + 1:02} - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.ukey.{index}",
    ),
    "link_output_open": OlarmButtonEntityDescription(
        key="link_output_open",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_link_output_open", device_id, index, link_id
        ),
        name_fn=lambda index, label, link_name: (
            f"{link_name} Output {index + 1:02} Open - {label}"
        ),
        unique_id_fn=lambda device_id, index, link_id: (
            f"{device_id}_{link_id}.link_output_open.{index}"
        ),
    ),
    "link_output_close": OlarmButtonEntityDescription(
        key="link_output_close",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_link_output_close", device_id, index, link_id
        ),
        name_fn=lambda index, label, link_name: (
            f"{link_name} Output {index + 1:02} Close - {label}"
        ),
        unique_id_fn=lambda device_id, index, link_id: (
            f"{device_id}_{link_id}.link_output_close.{index}"
        ),
    ),
    "link_output_pulse": OlarmButtonEntityDescription(
        key="link_output_pulse",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_link_output_pulse", device_id, index, link_id
        ),
        name_fn=lambda index, label, link_name: (
            f"{link_name} Output {index + 1:02} Pulse - {label}"
        ),
        unique_id_fn=lambda device_id, index, link_id: (
            f"{device_id}_{link_id}.link_output_pulse.{index}"
        ),
    ),
    "link_relay_unlatch": OlarmButtonEntityDescription(
        key="link_relay_unlatch",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_link_relay_unlatch", device_id, index, link_id
        ),
        name_fn=lambda index, label, link_name: (
            f"{link_name} Relay {index + 1:02} Unlatch - {label}"
        ),
        unique_id_fn=lambda device_id, index, link_id: (
            f"{device_id}_{link_id}.link_relay_unlatch.{index}"
        ),
    ),
    "link_relay_latch": OlarmButtonEntityDescription(
        key="link_relay_latch",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_link_relay_latch", device_id, index, link_id
        ),
        name_fn=lambda index, label, link_name: (
            f"{link_name} Relay {index + 1:02} Latch - {label}"
        ),
        unique_id_fn=lambda device_id, index, link_id: (
            f"{device_id}_{link_id}.link_relay_latch.{index}"
        ),
    ),
    "link_relay_pulse": OlarmButtonEntityDescription(
        key="link_relay_pulse",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_link_relay_pulse", device_id, index, link_id
        ),
        name_fn=lambda index, label, link_name: (
            f"{link_name} Relay {index + 1:02} Pulse - {label}"
        ),
        unique_id_fn=lambda device_id, index, link_id: (
            f"{device_id}_{link_id}.link_relay_pulse.{index}"
        ),
    ),
    "max_output_open": OlarmButtonEntityDescription(
        key="max_output_open",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_max_output_open", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"MAX Output {index + 1:02} Open - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.max_output_open.{index}",
    ),
    "max_output_close": OlarmButtonEntityDescription(
        key="max_output_close",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_max_output_close", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"MAX Output {index + 1:02} Close - {label}",
        unique_id_fn=lambda device_id, index, _: (
            f"{device_id}.max_output_close.{index}"
        ),
    ),
    "max_output_pulse": OlarmButtonEntityDescription(
        key="max_output_pulse",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_max_output_pulse", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"MAX Output {index + 1:02} Pulse - {label}",
        unique_id_fn=lambda device_id, index, _: (
            f"{device_id}.max_output_pulse.{index}"
        ),
    ),
    "hub_io_latch_on": OlarmButtonEntityDescription(
        key="hub_io_latch_on",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_hub_io_latch_on", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"HUB IO {index + 1:02} Latch On - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.hub_io_latch_on.{index}",
    ),
    "hub_io_latch_off": OlarmButtonEntityDescription(
        key="hub_io_latch_off",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_hub_io_latch_off", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"HUB IO {index + 1:02} Latch Off - {label}",
        unique_id_fn=lambda device_id, index, _: (
            f"{device_id}.hub_io_latch_off.{index}"
        ),
    ),
    "hub_io_toggle": OlarmButtonEntityDescription(
        key="hub_io_toggle",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_hub_io_toggle", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"HUB IO {index + 1:02} Toggle - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.hub_io_toggle.{index}",
    ),
    "hub_io_pulse": OlarmButtonEntityDescription(
        key="hub_io_pulse",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "device_hub_io_pulse", device_id, index, link_id
        ),
        name_fn=lambda index, label, _: f"HUB IO {index + 1:02} Pulse - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.hub_io_pulse.{index}",
    ),
    "node_io_latch_on": OlarmButtonEntityDescription(
        key="node_io_latch_on",
        press_fn=lambda coord, device_id, index, node_id: coord.send_command(
            "device_node_io_latch_on", device_id, index, node_id
        ),
        name_fn=lambda index, label, node_name: (
            f"{node_name} IO {index + 1:02} Latch On - {label}"
        ),
        unique_id_fn=lambda device_id, index, node_id: (
            f"{device_id}_{node_id}.node_io_latch_on.{index}"
        ),
    ),
    "node_io_latch_off": OlarmButtonEntityDescription(
        key="node_io_latch_off",
        press_fn=lambda coord, device_id, index, node_id: coord.send_command(
            "device_node_io_latch_off", device_id, index, node_id
        ),
        name_fn=lambda index, label, node_name: (
            f"{node_name} IO {index + 1:02} Latch Off - {label}"
        ),
        unique_id_fn=lambda device_id, index, node_id: (
            f"{device_id}_{node_id}.node_io_latch_off.{index}"
        ),
    ),
    "node_io_toggle": OlarmButtonEntityDescription(
        key="node_io_toggle",
        press_fn=lambda coord, device_id, index, node_id: coord.send_command(
            "device_node_io_toggle", device_id, index, node_id
        ),
        name_fn=lambda index, label, node_name: (
            f"{node_name} IO {index + 1:02} Toggle - {label}"
        ),
        unique_id_fn=lambda device_id, index, node_id: (
            f"{device_id}_{node_id}.node_io_toggle.{index}"
        ),
    ),
    "node_io_pulse": OlarmButtonEntityDescription(
        key="node_io_pulse",
        press_fn=lambda coord, device_id, index, node_id: coord.send_command(
            "device_node_io_pulse", device_id, index, node_id
        ),
        name_fn=lambda index, label, node_name: (
            f"{node_name} IO {index + 1:02} Pulse - {label}"
        ),
        unique_id_fn=lambda device_id, index, node_id: (
            f"{device_id}_{node_id}.node_io_pulse.{index}"
        ),
    ),
    "user_panic": OlarmButtonEntityDescription(
        key="user_panic",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "user_panic", device_id
        ),
        name_fn=lambda index, label, link_name: "User Panic",
        unique_id_fn=lambda device_id, index, link_id: f"{device_id}.user_panic",
    ),
    "user_panic_fire": OlarmButtonEntityDescription(
        key="user_panic_fire",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "user_panic_fire", device_id
        ),
        name_fn=lambda index, label, link_name: "User Panic Fire",
        unique_id_fn=lambda device_id, index, link_id: (f"{device_id}.user_panic_fire"),
    ),
    "user_panic_medical": OlarmButtonEntityDescription(
        key="user_panic_medical",
        press_fn=lambda coord, device_id, index, link_id: coord.send_command(
            "user_panic_medical", device_id
        ),
        name_fn=lambda index, label, link_name: "User Panic Medical",
        unique_id_fn=lambda device_id, index, link_id: (
            f"{device_id}.user_panic_medical"
        ),
    ),
    "area-part-arm-1": OlarmButtonEntityDescription(
        key="area_part_arm_1",
        press_fn=lambda coord, device_id, area_num, _link_id: coord.send_command(
            "device_area_part_arm", device_id, area_num, part_num=1
        ),
        name_fn=lambda index, label, _: f"Area {index + 1:02} Partial Arm 1 - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.area_part_arm_1.{index}",
    ),
    "area-part-arm-2": OlarmButtonEntityDescription(
        key="area_part_arm_2",
        press_fn=lambda coord, device_id, area_num, _link_id: coord.send_command(
            "device_area_part_arm", device_id, area_num, part_num=2
        ),
        name_fn=lambda index, label, _: f"Area {index + 1:02} Partial Arm 2 - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.area_part_arm_2.{index}",
    ),
    "area-part-arm-3": OlarmButtonEntityDescription(
        key="area_part_arm_3",
        press_fn=lambda coord, device_id, area_num, _link_id: coord.send_command(
            "device_area_part_arm", device_id, area_num, part_num=3
        ),
        name_fn=lambda index, label, _: f"Area {index + 1:02} Partial Arm 3 - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.area_part_arm_3.{index}",
    ),
    "area-part-arm-4": OlarmButtonEntityDescription(
        key="area_part_arm_4",
        press_fn=lambda coord, device_id, area_num, _link_id: coord.send_command(
            "device_area_part_arm", device_id, area_num, part_num=4
        ),
        name_fn=lambda index, label, _: f"Area {index + 1:02} Partial Arm 4 - {label}",
        unique_id_fn=lambda device_id, index, _: f"{device_id}.area_part_arm_4.{index}",
    ),
    "area-custom-arm-1": OlarmButtonEntityDescription(
        key="area_custom_arm_1",
        press_fn=lambda coord, device_id, area_num, _link_id: coord.send_command(
            "device_area_custom_arm", device_id, area_num, part_num=1
        ),
        name_fn=lambda index, label, _: f"Area {index + 1:02} Custom Arm 1 - {label}",
        unique_id_fn=lambda device_id, index, _: (
            f"{device_id}.area_custom_arm_1.{index}"
        ),
    ),
    "area-custom-arm-2": OlarmButtonEntityDescription(
        key="area_custom_arm_2",
        press_fn=lambda coord, device_id, area_num, _link_id: coord.send_command(
            "device_area_custom_arm", device_id, area_num, part_num=2
        ),
        name_fn=lambda index, label, _: f"Area {index + 1:02} Custom Arm 2 - {label}",
        unique_id_fn=lambda device_id, index, _: (
            f"{device_id}.area_custom_arm_2.{index}"
        ),
    ),
    "area-custom-arm-3": OlarmButtonEntityDescription(
        key="area_custom_arm_3",
        press_fn=lambda coord, device_id, area_num, _link_id: coord.send_command(
            "device_area_custom_arm", device_id, area_num, part_num=3
        ),
        name_fn=lambda index, label, _: f"Area {index + 1:02} Custom Arm 3 - {label}",
        unique_id_fn=lambda device_id, index, _: (
            f"{device_id}.area_custom_arm_3.{index}"
        ),
    ),
    "area-custom-arm-4": OlarmButtonEntityDescription(
        key="area_custom_arm_4",
        press_fn=lambda coord, device_id, area_num, _link_id: coord.send_command(
            "device_area_custom_arm", device_id, area_num, part_num=4
        ),
        name_fn=lambda index, label, _: f"Area {index + 1:02} Custom Arm 4 - {label}",
        unique_id_fn=lambda device_id, index, _: (
            f"{device_id}.area_custom_arm_4.{index}"
        ),
    ),
}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add buttons for a config entry."""

    # get coordinator
    coordinator = config_entry.runtime_data.coordinator

    # init buttons
    buttons: list[OlarmButton] = []

    # load buttons based on device configuration
    load_zone_buttons(coordinator, config_entry, buttons)
    load_pgm_buttons(coordinator, config_entry, buttons)
    load_link_output_buttons(coordinator, config_entry, buttons)
    load_link_relay_buttons(coordinator, config_entry, buttons)
    load_max_output_buttons(coordinator, config_entry, buttons)
    load_hub_io_buttons(coordinator, config_entry, buttons)
    load_node_io_buttons(coordinator, config_entry, buttons)
    load_user_panic_button(coordinator, config_entry, buttons)
    load_area_part_arm_buttons(coordinator, config_entry, buttons)
    load_area_custom_arm_buttons(coordinator, config_entry, buttons)

    _LOGGER.debug("Button: adding %d entities", len(buttons))
    async_add_entities(buttons)


def load_zone_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load zone bypass/unbypass buttons if enabled."""

    device_id = config_entry.data["device_id"]
    zones = coordinator.data.device_state.get("zones", [])
    labels = coordinator.data.device_profile.get("zonesLabels", [])

    for zone_index, _ in enumerate(zones):
        zone_label = labels[zone_index] if zone_index < len(labels) else ""
        buttons.extend(
            [
                OlarmButton(
                    coordinator,
                    BUTTON_DESCRIPTIONS["zone_bypass"],
                    device_id,
                    zone_index,
                    zone_label,
                ),
                OlarmButton(
                    coordinator,
                    BUTTON_DESCRIPTIONS["zone_unbypass"],
                    device_id,
                    zone_index,
                    zone_label,
                ),
            ]
        )


def load_pgm_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load PGM and utility key buttons."""
    device_id = config_entry.data["device_id"]
    device_profile = coordinator.data.device_profile

    # Load PGM buttons
    pgm_controls = device_profile.get("pgmControl")
    if pgm_controls:
        pgm_labels = device_profile.get("pgmLabels", [])
        for pgm_index, pgm_control in enumerate(pgm_controls):
            # Default to "000" if pgm_control is empty
            if not pgm_control:
                pgm_control = "000"
            if pgm_control[0] == "1":  # PGM is enabled
                pgm_label = pgm_labels[pgm_index] if pgm_index < len(pgm_labels) else ""
                # Add open/close buttons
                if pgm_control[1] == "1":
                    buttons.extend(
                        [
                            OlarmButton(
                                coordinator,
                                BUTTON_DESCRIPTIONS["pgm_open"],
                                device_id,
                                pgm_index,
                                pgm_label,
                            ),
                            OlarmButton(
                                coordinator,
                                BUTTON_DESCRIPTIONS["pgm_close"],
                                device_id,
                                pgm_index,
                                pgm_label,
                            ),
                        ]
                    )
                # Add pulse button
                if pgm_control[2] == "1":
                    buttons.append(
                        OlarmButton(
                            coordinator,
                            BUTTON_DESCRIPTIONS["pgm_pulse"],
                            device_id,
                            pgm_index,
                            pgm_label,
                        )
                    )

    # Load utility key buttons
    ukeys_controls = device_profile.get("ukeysControl")
    if ukeys_controls:
        ukeys_labels = device_profile.get("ukeysLabels", [])
        for ukey_index, ukey_control in enumerate(ukeys_controls):
            if ukey_control == 1:  # Utility key is enabled
                ukey_label = (
                    ukeys_labels[ukey_index] if ukey_index < len(ukeys_labels) else ""
                )
                buttons.append(
                    OlarmButton(
                        coordinator,
                        BUTTON_DESCRIPTIONS["ukey"],
                        device_id,
                        ukey_index,
                        ukey_label,
                    )
                )


def load_link_output_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load LINK output buttons."""
    device_id = config_entry.data["device_id"]
    device_profile_links = coordinator.data.device_profile_links

    if not device_profile_links:
        return

    for link_id, link_data in device_profile_links.items():
        link_name = link_data.get("name", "Unnamed Link")
        io_outputs = link_data.get("io", [])

        for io_index, io in enumerate(io_outputs):
            # Only create buttons for enabled outputs
            if io.get("enabled") and io.get("type") == "output":
                io_label = io.get("label", "")
                output_mode = io.get("outputMode")

                # Add latch open/close buttons
                if output_mode == "latch":
                    buttons.extend(
                        [
                            OlarmButton(
                                coordinator,
                                BUTTON_DESCRIPTIONS["link_output_open"],
                                device_id,
                                io_index,
                                io_label,
                                link_id,
                                link_name,
                            ),
                            OlarmButton(
                                coordinator,
                                BUTTON_DESCRIPTIONS["link_output_close"],
                                device_id,
                                io_index,
                                io_label,
                                link_id,
                                link_name,
                            ),
                        ]
                    )
                # Add pulse button
                elif output_mode == "pulse":
                    buttons.append(
                        OlarmButton(
                            coordinator,
                            BUTTON_DESCRIPTIONS["link_output_pulse"],
                            device_id,
                            io_index,
                            io_label,
                            link_id,
                            link_name,
                        )
                    )


def load_link_relay_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load LINK relay buttons."""
    device_id = config_entry.data["device_id"]
    device_profile_links = coordinator.data.device_profile_links

    if not device_profile_links:
        return

    for link_id, link_data in device_profile_links.items():
        link_name = link_data.get("name", "Unnamed Link")
        relay_items = link_data.get("relays", [])

        for relay_index, relay in enumerate(relay_items):
            # Only create buttons for enabled relays
            if relay.get("enabled"):
                relay_label = relay.get("label", "")
                relay_mode = relay.get("relayMode")

                # Add latch/unlatch buttons
                if relay_mode == "latch":
                    buttons.extend(
                        [
                            OlarmButton(
                                coordinator,
                                BUTTON_DESCRIPTIONS["link_relay_unlatch"],
                                device_id,
                                relay_index,
                                relay_label,
                                link_id,
                                link_name,
                            ),
                            OlarmButton(
                                coordinator,
                                BUTTON_DESCRIPTIONS["link_relay_latch"],
                                device_id,
                                relay_index,
                                relay_label,
                                link_id,
                                link_name,
                            ),
                        ]
                    )
                # Add pulse button
                elif relay_mode == "pulse":
                    buttons.append(
                        OlarmButton(
                            coordinator,
                            BUTTON_DESCRIPTIONS["link_relay_pulse"],
                            device_id,
                            relay_index,
                            relay_label,
                            link_id,
                            link_name,
                        )
                    )


def load_max_output_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load MAX output buttons."""
    device_id = config_entry.data["device_id"]
    device_profile_io = coordinator.data.device_profile_io

    if not device_profile_io or not device_profile_io.get("io"):
        return

    for io_index, io in enumerate(device_profile_io.get("io", [])):
        # Only create buttons for enabled outputs
        if io.get("enabled") and io.get("type") == "output":
            io_label = io.get("label", "")
            output_mode = io.get("outputMode")

            # Add latch open/close buttons
            if output_mode == "latch":
                buttons.extend(
                    [
                        OlarmButton(
                            coordinator,
                            BUTTON_DESCRIPTIONS["max_output_open"],
                            device_id,
                            io_index,
                            io_label,
                        ),
                        OlarmButton(
                            coordinator,
                            BUTTON_DESCRIPTIONS["max_output_close"],
                            device_id,
                            io_index,
                            io_label,
                        ),
                    ]
                )
            # Add pulse button
            elif output_mode == "pulse":
                buttons.append(
                    OlarmButton(
                        coordinator,
                        BUTTON_DESCRIPTIONS["max_output_pulse"],
                        device_id,
                        io_index,
                        io_label,
                    )
                )


def load_hub_io_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load Olarm ONE HUB IO buttons."""
    device_id = config_entry.data["device_id"]
    device_profile_io = coordinator.data.device_profile_io

    if not device_profile_io or not device_profile_io.get("io"):
        return

    for io_index, io in enumerate(device_profile_io.get("io", [])):
        # Only create buttons for IOs set up as outputs (MAX IOs have no direction),
        # an output linked to an area indicator or siren cannot be controlled
        if io.get("direction") == "CONTROL" and not io.get("linked"):
            io_label = io.get("label", "")
            output_mode = io.get("outputMode")

            # Only the buttons for the output's mode, all of them if not reported
            if output_mode == "pulse":
                keys: tuple[str, ...] = ("hub_io_pulse",)
            elif output_mode == "latch":
                keys = ("hub_io_latch_on", "hub_io_latch_off", "hub_io_toggle")
            else:
                keys = (
                    "hub_io_latch_on",
                    "hub_io_latch_off",
                    "hub_io_toggle",
                    "hub_io_pulse",
                )
            for key in keys:
                buttons.append(
                    OlarmButton(
                        coordinator,
                        BUTTON_DESCRIPTIONS[key],
                        device_id,
                        io_index,
                        io_label,
                    )
                )


def load_node_io_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load Olarm ONE node (Olarm CONNECT / Olarm ENTRY) IO buttons."""
    device_id = config_entry.data["device_id"]
    device_profile_nodes = coordinator.data.device_profile_nodes

    if not device_profile_nodes:
        return

    for node_id, node_data in device_profile_nodes.items():
        node_name = node_data.get("name") or node_data.get("type") or "Node"

        for io_index, io in enumerate(node_data.get("io", [])):
            # Only create buttons for IOs set up as outputs, an output linked to
            # an area indicator or siren cannot be controlled
            if io.get("direction") == "CONTROL" and not io.get("linked"):
                io_label = io.get("label", "")
                output_mode = io.get("outputMode")

                # Only the buttons for the output's mode, all of them if not reported
                if output_mode == "pulse":
                    keys: tuple[str, ...] = ("node_io_pulse",)
                elif output_mode == "latch":
                    keys = ("node_io_latch_on", "node_io_latch_off", "node_io_toggle")
                else:
                    keys = (
                        "node_io_latch_on",
                        "node_io_latch_off",
                        "node_io_toggle",
                        "node_io_pulse",
                    )
                for key in keys:
                    buttons.append(
                        OlarmButton(
                            coordinator,
                            BUTTON_DESCRIPTIONS[key],
                            device_id,
                            io_index,
                            io_label,
                            node_id,
                            node_name,
                        )
                    )


def load_user_panic_button(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load user panic, fire panic and medical panic buttons."""

    device_id = config_entry.data["device_id"]

    buttons.append(
        OlarmButton(
            coordinator,
            BUTTON_DESCRIPTIONS["user_panic"],
            device_id,
            0,
            "User Panic",
        )
    )
    buttons.append(
        OlarmButton(
            coordinator,
            BUTTON_DESCRIPTIONS["user_panic_fire"],
            device_id,
            0,
            "User Panic Fire",
        )
    )
    buttons.append(
        OlarmButton(
            coordinator,
            BUTTON_DESCRIPTIONS["user_panic_medical"],
            device_id,
            0,
            "User Panic Medical",
        )
    )


def load_area_part_arm_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load partial arm buttons for each area based on alarmTypeActions."""
    device_id = config_entry.data["device_id"]
    area_actions: list[str] = coordinator.data.device_alarm_type_actions.get(
        "areas", []
    )
    areas = coordinator.data.device_state.get("areas", [])
    areas_labels = coordinator.data.device_profile.get("areasLabels", [])

    for action in area_actions:
        if not action.startswith("area-part-arm-"):
            continue

        description = BUTTON_DESCRIPTIONS[action]

        for area_index in range(len(areas)):
            area_label = (
                areas_labels[area_index]
                if area_index < len(areas_labels)
                else f"Area {area_index + 1}"
            )
            buttons.append(
                OlarmButton(
                    coordinator,
                    description,
                    device_id,
                    area_index,
                    area_label,
                )
            )


def load_area_custom_arm_buttons(
    coordinator: OlarmDataUpdateCoordinator,
    config_entry: ConfigEntry,
    buttons: list[OlarmButton],
) -> None:
    """Load custom arm buttons for specific area/profile pairs from alarmTypeActions.

    Custom arm actions are reported per area/profile (e.g. ``area-3-custom-arm-2``),
    so each action maps to exactly one button rather than fanning out across all
    areas.
    """
    device_id = config_entry.data["device_id"]
    area_actions: list[str] = coordinator.data.device_alarm_type_actions.get(
        "areas", []
    )
    areas = coordinator.data.device_state.get("areas", [])
    areas_labels = coordinator.data.device_profile.get("areasLabels", [])

    for action in area_actions:
        # Expected format: "area-<A>-custom-arm-<P>"
        parts = action.split("-")
        if (
            len(parts) != 5
            or parts[0] != "area"
            or parts[2] != "custom"
            or parts[3] != "arm"
            or not parts[1].isdigit()
            or not parts[4].isdigit()
        ):
            continue

        area_index = int(parts[1]) - 1
        part_num = int(parts[4])

        # Skip actions for areas that aren't reported by the device
        if not 0 <= area_index < len(areas):
            continue

        description = BUTTON_DESCRIPTIONS.get(f"area-custom-arm-{part_num}")
        if description is None:
            continue

        area_label = (
            areas_labels[area_index]
            if area_index < len(areas_labels)
            else f"Area {area_index + 1}"
        )
        buttons.append(
            OlarmButton(
                coordinator,
                description,
                device_id,
                area_index,
                area_label,
            )
        )


class OlarmButton(OlarmEntity, ButtonEntity):
    """Define an Olarm Button."""

    entity_description: OlarmButtonEntityDescription

    def __init__(
        self,
        coordinator: OlarmDataUpdateCoordinator,
        description: OlarmButtonEntityDescription,
        device_id: str,
        button_index: int,
        button_label: str,
        link_id: str | None = None,
        link_name: str | None = None,
    ) -> None:
        """Initialize the button."""

        # Initialize base entity
        super().__init__(coordinator, device_id)

        # Store description
        self.entity_description = description

        # Store button-specific attributes
        self.button_index = button_index
        self.button_label = button_label
        self.link_id = link_id
        self.link_name = link_name

        # Set unique ID and name using description functions
        self._attr_unique_id = self.entity_description.unique_id_fn(
            device_id, button_index, link_id
        )
        self._attr_name = self.entity_description.name_fn(
            button_index, button_label, link_name
        )

    async def async_press(self) -> None:
        """Handle the button press."""
        _LOGGER.debug("Button: pressed (name=%s, key=%s)", self._attr_name, self.entity_description.key)

        result = await self.entity_description.press_fn(
            self.coordinator, self.device_id, self.button_index + 1, self.link_id
        )

        if (
            self.entity_description.key
            in ("user_panic", "user_panic_fire", "user_panic_medical")
            and result
        ):
            message = result.get("actionMsg", "Panic button failed")
            async_create(
                self.hass,
                message,
                title="Olarm user panic",
            )
