import unittest, uuid
from skynet_core.smart_home import validate_action_intent, validate_device, validate_device_catalog

class SmartHomeContractTests(unittest.TestCase):
 def setUp(self):
  self.device={"schema_version":1,"device_id":str(uuid.uuid4()),"entity_id":"light.living_room","domain":"light","name":"Living room light","area":"Living room","capabilities":["turn_on","turn_off"],"safety_class":"ordinary","source":"manual_import"}
  self.catalog=validate_device_catalog([self.device])
 def intent(self,**changes):
  v={"schema_version":1,"intent_id":str(uuid.uuid4()),"entity_id":"light.living_room","action":"turn_on","parameters":{},"requested_at":"2026-12-08T12:00:00Z","requested_by":"local_user"}; v.update(changes); return v
 def test_valid_device(self): self.assertEqual(validate_device(self.device)["domain"],"light")
 def test_rejects_entity_domain_mismatch(self):
  with self.assertRaisesRegex(ValueError,"does not match"): validate_device({**self.device,"entity_id":"switch.living_room"})
 def test_rejects_unknown_domain_and_duplicate_entities(self):
  with self.assertRaises(ValueError): validate_device({**self.device,"domain":"shell"})
  with self.assertRaisesRegex(ValueError,"duplicate"): validate_device_catalog([self.device,{**self.device,"device_id":str(uuid.uuid4())}])
 def test_sensor_cannot_advertise_actuator_capabilities(self):
  with self.assertRaisesRegex(ValueError,"sensor domains"): validate_device({**self.device,"domain":"sensor","entity_id":"sensor.temperature","capabilities":["turn_on"]})
 def test_action_requires_approval_and_never_executes(self):
  result=validate_action_intent(self.intent(),self.catalog); self.assertEqual(result["decision"],"approval_required"); self.assertEqual(result["execution"],"not_implemented")
 def test_unknown_device_and_unlisted_action_rejected(self):
  with self.assertRaises(PermissionError): validate_action_intent(self.intent(entity_id="light.unknown"),self.catalog)
  with self.assertRaises(PermissionError): validate_action_intent(self.intent(action="unlock"),self.catalog)
 def test_safety_critical_device_denied(self):
  lock={**self.device,"entity_id":"switch.front_door","domain":"switch","safety_class":"door_lock"}
  result=validate_action_intent(self.intent(entity_id="switch.front_door"),validate_device_catalog([lock])); self.assertEqual(result["decision"],"deny")
 def test_cover_actuation_is_denied_by_default(self):
  cover={"schema_version":1,"device_id":str(uuid.uuid4()),"entity_id":"cover.garage_door","domain":"cover","name":"Garage door","area":"Garage","capabilities":["open_cover","close_cover"],"safety_class":"ordinary","source":"manual_import"}
  intent=self.intent(entity_id="cover.garage_door",action="open_cover")
  with self.assertRaises(PermissionError): validate_action_intent(intent,validate_device_catalog([cover]))
 def test_hvac_mode_requires_a_string(self):
  climate={"schema_version":1,"device_id":str(uuid.uuid4()),"entity_id":"climate.house","domain":"climate","name":"Thermostat","area":"Home","capabilities":["set_hvac_mode"],"safety_class":"ordinary","source":"manual_import"}
  intent=self.intent(entity_id="climate.house",action="set_hvac_mode",parameters={"hvac_mode":[]})
  with self.assertRaisesRegex(ValueError,"unsupported HVAC mode"): validate_action_intent(intent,validate_device_catalog([climate]))
 def test_parameter_ranges_bounded(self):
  climate={**self.device,"entity_id":"climate.house","domain":"climate","capabilities":["set_temperature"]}
  good=self.intent(entity_id="climate.house",action="set_temperature",parameters={"temperature":20})
  self.assertEqual(validate_action_intent(good,validate_device_catalog([climate]))["decision"],"approval_required")
  with self.assertRaisesRegex(ValueError,"between 5 and 35"): validate_action_intent({**good,"parameters":{"temperature":80}},validate_device_catalog([climate]))
 def test_rejects_action_type_and_extra_parameters(self):
  with self.assertRaisesRegex(ValueError,"action must be a string"): validate_action_intent(self.intent(action=[]),self.catalog)
  climate={"schema_version":1,"device_id":str(uuid.uuid4()),"entity_id":"climate.house","domain":"climate","name":"Thermostat","area":"Home","capabilities":["set_temperature"],"safety_class":"ordinary","source":"manual_import"}
  intent=self.intent(entity_id="climate.house",action="set_temperature",parameters={"temperature":20,"unexpected":True})
  with self.assertRaisesRegex(ValueError,"only temperature"): validate_action_intent(intent,[climate])
 def test_naive_timestamps_and_extra_fields_rejected(self):
  with self.assertRaisesRegex(ValueError,"timezone"): validate_action_intent(self.intent(requested_at="2026-12-08T12:00:00"),self.catalog)
  with self.assertRaisesRegex(ValueError,"fields"): validate_action_intent({**self.intent(),"shell":"true"},self.catalog)

if __name__=="__main__": unittest.main()
