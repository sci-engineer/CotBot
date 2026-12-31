# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""LLM / Model Context Protocol (MCP) tool definitions & dispatcher for CotBot Head.

Works identically across `mcu-mod` (ESP32-P4), `ard-mod` (Arduino UNO Q), and `--sim`
via `CotBotHeadClient`. Plug `MCP_TOOLS` directly into an MCP server, Gemini tool-calling,
or OpenAI function-calling loop.
"""

from __future__ import annotations

import base64
from typing import Any

from cotbot_head.client import CotBotHeadClient

MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "cotbot_get_capabilities",
        "description": "Query CotBot head hardware variant, cameras, stereo baseline, LCD resolution, sensors & storage.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "cotbot_look_at",
        "description": "Move CotBot's head pan/tilt smoothly (auto-clamped to safe mechanical limits) with eye-first gaze.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pan_deg": {"type": "number", "minimum": -168.0, "maximum": 168.0},
                "tilt_deg": {"type": "number", "minimum": -60.0, "maximum": 35.0},
                "max_vel_deg_s": {"type": "number", "minimum": 10.0, "maximum": 300.0},
            },
        },
    },
    {
        "name": "cotbot_display_face",
        "description": "Set CotBot's expressive LCD eyes and gaze direction.",
        "inputSchema": {
            "type": "object",
            "required": ["expression"],
            "properties": {
                "expression": {
                    "type": "string",
                    "enum": ["neutral", "happy", "curious", "listening", "thinking", "sleeping", "surprised", "alert"],
                },
                "gaze_x": {"type": "number", "minimum": -1.0, "maximum": 1.0},
                "gaze_y": {"type": "number", "minimum": -1.0, "maximum": 1.0},
            },
        },
    },
    {
        "name": "cotbot_display_text",
        "description": "Show a message card or subtitle bar on CotBot's DSI LCD.",
        "inputSchema": {
            "type": "object",
            "required": ["body"],
            "properties": {
                "title": {"type": "string"},
                "body": {"type": "string"},
                "layer": {"type": "string", "enum": ["base", "subtitle"], "default": "base"},
            },
        },
    },
    {
        "name": "cotbot_capture_image",
        "description": "Capture a JPEG image from CotBot's camera (cam0, cam1, or stereo pair) for VLM vision reasoning.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "camera_id": {"type": "string", "enum": ["cam0", "cam1", "stereo"], "default": "cam0"},
            },
        },
    },
    {
        "name": "cotbot_get_sensors",
        "description": "Read latest IMU quaternion, 8x8 ToF depth matrix, 24 GHz radar presence, DOA azimuth & servo pose.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "cotbot_play_motion",
        "description": "Execute a stored keyframe motion choreography from storage/motions/ (e.g. friendly_nod.json).",
        "inputSchema": {
            "type": "object",
            "required": ["asset"],
            "properties": {
                "asset": {"type": "string"},
                "loop": {"type": "boolean", "default": False},
            },
        },
    },
]


def dispatch_mcp_tool(client: CotBotHeadClient, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
    if tool_name == "cotbot_get_capabilities":
        return client.capabilities()
    if tool_name == "cotbot_look_at":
        return client.set_motion_target(
            pan_deg=args.get("pan_deg"),
            tilt_deg=args.get("tilt_deg"),
            max_vel_deg_s=args.get("max_vel_deg_s"),
        )
    if tool_name == "cotbot_display_face":
        return client.display_face(
            args["expression"],
            gaze_x=float(args.get("gaze_x", 0.0)),
            gaze_y=float(args.get("gaze_y", 0.0)),
        )
    if tool_name == "cotbot_display_text":
        return client.display_text(
            args["body"],
            title=args.get("title"),
            layer=args.get("layer", "base"),
        )
    if tool_name == "cotbot_capture_image":
        cam = args.get("camera_id", "cam0")
        snap = client.capture_snapshot(cam)
        if isinstance(snap, bytes):
            return {"camera_id": cam, "mime_type": "image/jpeg", "data_b64": base64.b64encode(snap).decode("ascii")}
        return snap
    if tool_name == "cotbot_get_sensors":
        return client.sensors_snapshot()
    if tool_name == "cotbot_play_motion":
        return client.play_motion(asset=args["asset"], loop=bool(args.get("loop", False)))
    raise ValueError(f"Unknown CotBot MCP tool '{tool_name}'")
