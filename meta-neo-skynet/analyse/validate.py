from datetime import datetime

def parse_iso(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))

def validate_business_rules(record: dict) -> list[str]:
    errors: list[str] = []
    src_t = parse_iso(record["source"]["retrieved_at"])
    obs_t = parse_iso(record["observation"]["observed_at"])
    rel_t = parse_iso(record["reliability"]["assessed_at"])
    if rel_t < src_t:
        errors.append("reliability.assessed_at kan ikke være før source.retrieved_at")
    if record["source"]["type"] != "weather_sensor" and src_t < obs_t:
        errors.append("source.retrieved_at er før observation.observed_at")
    rel = record["reliability"]
    if (rel["source_rating"] == "F" or rel["information_rating"] == "6") and not rel.get("notes", "").strip():
        errors.append("Manglende begrunnelse i reliability.notes ved ukjent vurdering")
    log = record["audit_log"]
    for i in range(1, len(log)):
        if parse_iso(log[i]["timestamp"]) < parse_iso(log[i-1]["timestamp"]):
            errors.append(f"audit_log[{i}] har tidsstempel før forrige hendelse")
        if log[i].get("prev_hash") != log[i-1]["payload_hash"]:
            errors.append(f"audit_log[{i}].prev_hash matcher ikke forrige payload_hash")
    return errors

if __name__ == "__main__":
    import json, sys
    rec = json.load(open(sys.argv[1]))
    errs = validate_business_rules(rec)
    print("GYLDIG" if not errs else "\n".join(errs))
