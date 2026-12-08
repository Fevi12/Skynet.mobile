"""Bounded, auditable SKYNET learning and policy-evolution engine."""
from __future__ import annotations
from datetime import datetime, timezone
import json, math, sqlite3, uuid
from typing import Any, Mapping

FEATURES = ("relevance", "confidence", "freshness", "priority")
DEFAULT_WEIGHTS = {name: 0.25 for name in FEATURES}
MAX_FEEDBACK = 5000

def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

def _features(value: Mapping[str, Any]) -> dict[str, float]:
    if not isinstance(value, Mapping) or set(value) != set(FEATURES):
        raise ValueError("features must contain exactly: " + ", ".join(FEATURES))
    clean = {}
    for name in FEATURES:
        item = value[name]
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise ValueError(f"{name} must be a finite number from 0 to 1")
        item = float(item)
        if not math.isfinite(item) or not 0 <= item <= 1:
            raise ValueError(f"{name} must be a finite number from 0 to 1")
        clean[name] = item
    return clean

def _weights(value: Mapping[str, Any]) -> dict[str, float]:
    clean = _features(value)
    total = sum(clean.values())
    if total <= 0:
        raise ValueError("policy weights must have a positive sum")
    return {name: clean[name] / total for name in FEATURES}

class AdaptivePolicy:
    """SQLite-backed adaptive scorer with reviewed, reversible policy versions."""
    def __init__(self, db: str | sqlite3.Connection = ":memory:") -> None:
        self._owns_db = not isinstance(db, sqlite3.Connection)
        self.db = sqlite3.connect(db) if self._owns_db else db
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS adaptive_state (
                singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                version INTEGER NOT NULL, weights_json TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS adaptive_versions (
                version INTEGER PRIMARY KEY, weights_json TEXT NOT NULL,
                reason TEXT NOT NULL, reviewer TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS adaptive_feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT, features_json TEXT NOT NULL,
                rating REAL NOT NULL CHECK(rating>=0 AND rating<=1),
                source TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS adaptive_proposals (
                proposal_id TEXT PRIMARY KEY, base_version INTEGER NOT NULL,
                weights_json TEXT NOT NULL, baseline_loss REAL NOT NULL,
                candidate_loss REAL NOT NULL, sample_count INTEGER NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected','stale')),
                created_at TEXT NOT NULL, reviewer TEXT
            );
            CREATE TRIGGER IF NOT EXISTS adaptive_versions_no_update
            BEFORE UPDATE ON adaptive_versions BEGIN
                SELECT RAISE(ABORT, 'adaptive versions are immutable');
            END;
            CREATE TRIGGER IF NOT EXISTS adaptive_versions_no_delete
            BEFORE DELETE ON adaptive_versions BEGIN
                SELECT RAISE(ABORT, 'adaptive versions are immutable');
            END;
            CREATE TRIGGER IF NOT EXISTS adaptive_feedback_no_update
            BEFORE UPDATE ON adaptive_feedback BEGIN
                SELECT RAISE(ABORT, 'adaptive feedback is append-only');
            END;
            CREATE TRIGGER IF NOT EXISTS adaptive_feedback_no_delete
            BEFORE DELETE ON adaptive_feedback BEGIN
                SELECT RAISE(ABORT, 'adaptive feedback is append-only');
            END;
        """)
        now = self._now()
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO adaptive_state VALUES(1,1,?,?)", (_json(DEFAULT_WEIGHTS), now))
            self.db.execute("INSERT OR IGNORE INTO adaptive_versions VALUES(1,?,?,?,?)",
                            (_json(DEFAULT_WEIGHTS), "initial policy", "system", now))

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    def close(self) -> None:
        if self._owns_db:
            self.db.close()

    def status(self) -> dict[str, Any]:
        row = self.db.execute("SELECT version,weights_json,updated_at FROM adaptive_state WHERE singleton=1").fetchone()
        count = self.db.execute("SELECT COUNT(*) FROM adaptive_feedback").fetchone()[0]
        pending = self.db.execute("SELECT COUNT(*) FROM adaptive_proposals WHERE status='pending'").fetchone()[0]
        return {"engine":"SKYNET_ADAPTIVE_POLICY","mode":"LOCAL_FEEDBACK_LEARNING",
                "version":row["version"],"weights":json.loads(row["weights_json"]),
                "feedback_count":count,"pending_proposals":pending,"last_updated":row["updated_at"],
                "source_rule":"Explicit user feedback only","code_mutation":False,
                "security_policy_mutation":False,"approval_required_for_promotion":True}

    def score(self, features: Mapping[str, Any]) -> dict[str, Any]:
        clean = _features(features); state = self.status()
        value = sum(clean[k] * state["weights"][k] for k in FEATURES)
        return {"score":round(value,6),"policy_version":state["version"],
                "features":clean,"weights":state["weights"]}

    def record_feedback(self, features: Mapping[str, Any], rating: float, *, source: str="user") -> int:
        clean = _features(features)
        if isinstance(rating,bool) or not isinstance(rating,(int,float)) or not math.isfinite(rating) or not 0 <= rating <= 1:
            raise ValueError("rating must be a finite number from 0 to 1")
        if not isinstance(source,str) or not source.strip() or len(source)>64:
            raise ValueError("source must be 1 to 64 characters")
        count = self.db.execute("SELECT COUNT(*) FROM adaptive_feedback").fetchone()[0]
        if count >= MAX_FEEDBACK:
            raise ValueError("feedback store is full; export or archive before adding more")
        with self.db:
            cursor = self.db.execute("INSERT INTO adaptive_feedback(features_json,rating,source,created_at) VALUES(?,?,?,?)",
                                     (_json(clean),float(rating),source.strip(),self._now()))
        return int(cursor.lastrowid)

    @staticmethod
    def _loss(rows, weights):
        if not rows: return math.inf
        errors=[]
        for row in rows:
            features=json.loads(row["features_json"])
            predicted=sum(features[k]*weights[k] for k in FEATURES)
            errors.append((predicted-row["rating"])**2)
        return sum(errors)/len(errors)

    def propose_update(self, *, min_samples:int=5, learning_rate:float=0.08, epochs:int=80) -> dict[str,Any]:
        if isinstance(min_samples,bool) or not isinstance(min_samples,int) or not 5<=min_samples<=500:
            raise ValueError("min_samples must be an integer from 5 to 500")
        if isinstance(learning_rate,bool) or not isinstance(learning_rate,(int,float)) or not math.isfinite(learning_rate) or not .001<=learning_rate<=.2:
            raise ValueError("learning_rate must be from 0.001 to 0.2")
        if isinstance(epochs,bool) or not isinstance(epochs,int) or not 1<=epochs<=500:
            raise ValueError("epochs must be from 1 to 500")
        rows=list(self.db.execute("SELECT features_json,rating FROM adaptive_feedback ORDER BY feedback_id DESC LIMIT 200"))
        rows.reverse()
        if len(rows)<min_samples:
            return {"status":"insufficient_feedback","required":min_samples,"available":len(rows)}
        split=max(1,min(len(rows)-1,int(len(rows)*.8)))
        train,validation=rows[:split],rows[split:]
        state=self.status(); baseline=dict(state["weights"]); candidate=dict(baseline)
        for _ in range(epochs):
            gradients={k:0.0 for k in FEATURES}
            for row in train:
                values=json.loads(row["features_json"])
                error=sum(values[k]*candidate[k] for k in FEATURES)-row["rating"]
                for key in FEATURES: gradients[key]+=2.0*error*values[key]/len(train)
            for key in FEATURES: candidate[key]=min(1.0,max(0.0,candidate[key]-float(learning_rate)*gradients[key]))
            total=sum(candidate.values())
            if total>0: candidate={k:candidate[k]/total for k in FEATURES}
        baseline_loss=self._loss(validation,baseline); candidate_loss=self._loss(validation,candidate)
        improvement=baseline_loss-candidate_loss
        if not math.isfinite(candidate_loss) or improvement<=1e-9:
            return {"status":"no_validated_improvement","baseline_loss":round(baseline_loss,8),
                    "candidate_loss":round(candidate_loss,8),"validation_samples":len(validation)}
        proposal_id=str(uuid.uuid4()); now=self._now()
        with self.db:
            self.db.execute("""INSERT INTO adaptive_proposals
                (proposal_id,base_version,weights_json,baseline_loss,candidate_loss,sample_count,status,created_at,reviewer)
                VALUES(?,?,?,?,?,?,'pending',?,NULL)""",
                (proposal_id,state["version"],_json(candidate),baseline_loss,candidate_loss,len(rows),now))
        return {"status":"pending_review","proposal_id":proposal_id,"base_version":state["version"],
                "candidate_weights":candidate,"baseline_loss":round(baseline_loss,8),
                "candidate_loss":round(candidate_loss,8),"improvement":round(improvement,8),
                "training_samples":len(train),"validation_samples":len(validation)}

    def approve(self, proposal_id:str, *, reviewer:str) -> dict[str,Any]:
        if not isinstance(proposal_id,str) or len(proposal_id)>64: raise ValueError("invalid proposal id")
        if not isinstance(reviewer,str) or not reviewer.strip() or len(reviewer)>80: raise ValueError("reviewer must be 1 to 80 characters")
        row=self.db.execute("SELECT * FROM adaptive_proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
        if row is None: raise KeyError("proposal not found")
        if row["status"]!="pending": raise ValueError("proposal is not pending review")
        current=self.status()
        if current["version"]!=row["base_version"]:
            with self.db: self.db.execute("UPDATE adaptive_proposals SET status='stale' WHERE proposal_id=?",(proposal_id,))
            raise ValueError("proposal is stale; create a new proposal")
        version=current["version"]+1; weights=_weights(json.loads(row["weights_json"])); now=self._now()
        with self.db:
            self.db.execute("UPDATE adaptive_state SET version=?,weights_json=?,updated_at=? WHERE singleton=1",(version,_json(weights),now))
            self.db.execute("INSERT INTO adaptive_versions VALUES(?,?,?,?,?)",(version,_json(weights),"reviewed adaptive proposal",reviewer.strip(),now))
            self.db.execute("UPDATE adaptive_proposals SET status='approved',reviewer=? WHERE proposal_id=?",(reviewer.strip(),proposal_id))
        return self.status()

    def reject(self, proposal_id:str, *, reviewer:str) -> None:
        if not isinstance(reviewer,str) or not reviewer.strip() or len(reviewer)>80: raise ValueError("reviewer must be 1 to 80 characters")
        with self.db:
            cursor=self.db.execute("UPDATE adaptive_proposals SET status='rejected',reviewer=? WHERE proposal_id=? AND status='pending'",(reviewer.strip(),proposal_id))
            if cursor.rowcount!=1: raise ValueError("pending proposal not found")

    def rollback(self, target_version:int, *, reviewer:str) -> dict[str,Any]:
        if isinstance(target_version,bool) or not isinstance(target_version,int) or target_version<1: raise ValueError("target_version must be a positive integer")
        if not isinstance(reviewer,str) or not reviewer.strip() or len(reviewer)>80: raise ValueError("reviewer must be 1 to 80 characters")
        row=self.db.execute("SELECT weights_json FROM adaptive_versions WHERE version=?",(target_version,)).fetchone()
        if row is None: raise KeyError("target version not found")
        current=self.status(); version=current["version"]+1; weights=_weights(json.loads(row["weights_json"])); now=self._now()
        with self.db:
            self.db.execute("UPDATE adaptive_state SET version=?,weights_json=?,updated_at=? WHERE singleton=1",(version,_json(weights),now))
            self.db.execute("INSERT INTO adaptive_versions VALUES(?,?,?,?,?)",(version,_json(weights),f"rollback to version {target_version}",reviewer.strip(),now))
        return self.status()

    def history(self, *, limit:int=50) -> list[dict[str,Any]]:
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=200: raise ValueError("limit must be from 1 to 200")
        rows=self.db.execute("SELECT version,weights_json,reason,reviewer,created_at FROM adaptive_versions ORDER BY version DESC LIMIT ?",(limit,)).fetchall()
        return [{"version":r["version"],"weights":json.loads(r["weights_json"]),"reason":r["reason"],
                 "reviewer":r["reviewer"],"created_at":r["created_at"]} for r in rows]
