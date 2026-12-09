"""Local-first smart-home device and action-intent safety contract.
Validates metadata and proposals only; performs no network I/O or actuation.
"""
from __future__ import annotations
from datetime import datetime
import re, uuid
from typing import Any

MAX_DEVICES = 500
ALLOWED_DOMAINS = {"binary_sensor", "sensor", "light", "switch", "climate", "fan", "cover", "media_player"}
READ_ONLY_DOMAINS = {"binary_sensor", "sensor"}
FORBIDDEN_SAFETY_CLASSES = {"alarm", "fire_safety", "smoke_detector", "carbon_monoxide_detector", "medical", "medical_device", "door_lock", "garage_door", "gas_valve", "water_safety", "security_system"}
ACTIONS = {
 "light": {"turn_on", "turn_off"}, "switch": {"turn_on", "turn_off"},
 "climate": {"set_temperature", "set_hvac_mode"},
 "fan": {"turn_on", "turn_off", "set_percentage"},
 # Cover actuators are denied by default because this domain may include garage doors.
 "media_player": {"media_play", "media_pause", "media_stop", "volume_set"},
}
_ENTITY = re.compile(r"^[a-z_]{2,32}\.[a-z0-9_]{1,64}$")
_SAFE_KEY = re.compile(r"^[a-z][a-z0-9_]{0,47}$")

def _uuid(value: Any, field: str) -> str:
 try: return str(uuid.UUID(value))
 except (ValueError, TypeError, AttributeError) as exc: raise ValueError(f"{field} must be a UUID") from exc

def _timestamp(value: Any, field: str) -> str:
 if not isinstance(value, str) or len(value) > 40: raise ValueError(f"{field} must be a bounded timezone-aware timestamp")
 try: parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
 except ValueError as exc: raise ValueError(f"{field} must be an ISO timestamp") from exc
 if parsed.tzinfo is None or parsed.utcoffset() is None: raise ValueError(f"{field} must include a timezone")
 return value

def validate_device(value: Any) -> dict[str, Any]:
 fields = {"schema_version","device_id","entity_id","domain","name","area","capabilities","safety_class","source"}
 if not isinstance(value,dict) or set(value)!=fields: raise ValueError("device descriptor fields do not match schema v1")
 if type(value["schema_version"]) is not int or value["schema_version"]!=1: raise ValueError("unsupported device schema version")
 result=dict(value); result["device_id"]=_uuid(value["device_id"],"device_id")
 entity=value["entity_id"]; domain=value["domain"]
 if not isinstance(entity,str) or not _ENTITY.fullmatch(entity): raise ValueError("entity_id must be a normalized domain.object_id")
 if not isinstance(domain,str) or domain not in ALLOWED_DOMAINS: raise ValueError("unsupported smart-home domain")
 if entity.split(".",1)[0]!=domain: raise ValueError("entity domain does not match descriptor domain")
 for field in ("name","area","safety_class","source"):
  item=value[field]
  if not isinstance(item,str) or len(item)>120 or (field=="name" and not item.strip()): raise ValueError(f"{field} must be a bounded string")
 caps=value["capabilities"]
 if not isinstance(caps,list) or len(caps)>16 or any(not isinstance(x,str) or not _SAFE_KEY.fullmatch(x) for x in caps) or len(set(caps))!=len(caps): raise ValueError("capabilities must be unique safe identifiers")
 if value["safety_class"] not in {"ordinary",*FORBIDDEN_SAFETY_CLASSES}: raise ValueError("unknown safety_class")
 if domain in READ_ONLY_DOMAINS and caps: raise ValueError("sensor domains must not advertise actuator capabilities")
 return result

def validate_device_catalog(value: Any) -> list[dict[str, Any]]:
 if not isinstance(value,list) or len(value)>MAX_DEVICES: raise ValueError(f"device catalog must contain at most {MAX_DEVICES} entries")
 devices=[validate_device(item) for item in value]
 ids=[d["device_id"] for d in devices]; entities=[d["entity_id"] for d in devices]
 if len(ids)!=len(set(ids)) or len(entities)!=len(set(entities)): raise ValueError("duplicate device_id or entity_id")
 return devices

def validate_action_intent(value: Any, catalog: list[dict[str, Any]]) -> dict[str, Any]:
 """Return a policy decision; never execute the proposed physical action."""
 fields={"schema_version","intent_id","entity_id","action","parameters","requested_at","requested_by"}
 if not isinstance(value,dict) or set(value)!=fields: raise ValueError("action intent fields do not match schema v1")
 if type(value["schema_version"]) is not int or value["schema_version"]!=1: raise ValueError("unsupported action schema version")
 result=dict(value); result["intent_id"]=_uuid(value["intent_id"],"intent_id")
 result["requested_at"]=_timestamp(value["requested_at"],"requested_at")
 requester=value["requested_by"]
 if not isinstance(requester,str) or not requester.strip() or len(requester)>80: raise ValueError("requested_by must be a bounded non-empty label")
 normalized_catalog=validate_device_catalog(catalog)
 device=next((d for d in normalized_catalog if d["entity_id"]==value["entity_id"]),None)
 if device is None: raise PermissionError("device is not in the approved local catalog")
 if device["safety_class"] in FORBIDDEN_SAFETY_CLASSES: return {**result,"decision":"deny","reason":"safety-critical device class"}
 domain=device["domain"]; action=value["action"]
 if not isinstance(action,str): raise ValueError("action must be a string")
 if domain in READ_ONLY_DOMAINS or action not in ACTIONS.get(domain,set()): raise PermissionError("action is not allowed for this device domain")
 if action not in device["capabilities"]: raise PermissionError("action is not declared by the device capability list")
 params=value["parameters"]
 if not isinstance(params,dict) or len(params)>32: raise ValueError("parameters must be a bounded object")
 if action=="set_temperature":
  if set(params)!={"temperature"}: raise ValueError("set_temperature requires only temperature")
  target=params.get("temperature")
  if type(target) not in (int,float) or not 5<=target<=35: raise ValueError("temperature must be between 5 and 35 degrees")
 elif action=="set_percentage":
  if set(params)!={"percentage"}: raise ValueError("set_percentage requires only percentage")
  target=params.get("percentage")
  if type(target) not in (int,float) or not 0<=target<=100: raise ValueError("percentage must be between 0 and 100")
 elif action=="volume_set":
  if set(params)!={"volume_level"}: raise ValueError("volume_set requires only volume_level")
  target=params.get("volume_level")
  if type(target) not in (int,float) or not 0<=target<=1: raise ValueError("volume_level must be between 0 and 1")
 elif action=="set_hvac_mode":
  if set(params)!={"hvac_mode"}: raise ValueError("set_hvac_mode requires only hvac_mode")
  mode=params.get("hvac_mode")
  if not isinstance(mode,str) or mode not in {"off","heat","cool","auto"}: raise ValueError("unsupported HVAC mode")
 elif params: raise ValueError("this action does not accept parameters")
 return {**result,"decision":"approval_required","reason":"actuator action requires explicit human confirmation","execution":"not_implemented"}
