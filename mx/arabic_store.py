"""بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ
Persistent Arabic-primary evidence journal, SQLite reference implementation.

All content is untrusted. This is local durable storage, not a hosted crawler.
Canonical Arabic records; translation rows never overwrite Arabic claims.
"""
from __future__ import annotations
import json
import sqlite3
from pathlib import Path
from hashlib import sha256
from mx.arabic_evidence import Lafz, validate_lafz, RawiLikeAudit, WebClaim, index_claim

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS lexemes (
  lafz_id TEXT PRIMARY KEY, arabic TEXT NOT NULL, source_sha256 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS senses (
  lafz_id TEXT NOT NULL REFERENCES lexemes(lafz_id),
  sense_id TEXT NOT NULL, explanation_ar TEXT NOT NULL,
  qarinah_json TEXT NOT NULL, hukm_ar TEXT NOT NULL,
  dalil_json TEXT NOT NULL, PRIMARY KEY(lafz_id,sense_id)
);
CREATE TABLE IF NOT EXISTS translations (
  lafz_id TEXT NOT NULL, sense_id TEXT NOT NULL,
  language TEXT NOT NULL, translation TEXT NOT NULL,
  FOREIGN KEY (lafz_id,sense_id) REFERENCES senses(lafz_id,sense_id),
  PRIMARY KEY (lafz_id,sense_id,language)
);
CREATE TABLE IF NOT EXISTS web_claims (
  claim_sha256 TEXT PRIMARY KEY, original_url TEXT NOT NULL,
  fetched_at_utc TEXT NOT NULL, statement_ar TEXT NOT NULL,
  status_ar TEXT NOT NULL, independent_evidence_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reviewer_audit (
  event_id TEXT PRIMARY KEY, model_id TEXT NOT NULL,
  question_id TEXT NOT NULL, claimed_sense_id TEXT NOT NULL,
  evidence_digest TEXT NOT NULL, reviewer_state TEXT NOT NULL,
  correction TEXT NOT NULL, independent_review_ref TEXT NOT NULL
);
"""

class StoreError(ValueError): pass

def open_store(path: str | Path) -> sqlite3.Connection:
    db=sqlite3.connect(str(path))
    db.executescript(SCHEMA)
    return db

def save_lafz(db: sqlite3.Connection, item: Lafz) -> str:
    validate_lafz(item)
    lafz_id=sha256(item.arabic.encode("utf-8")).hexdigest()
    with db:
        db.execute("INSERT OR IGNORE INTO lexemes VALUES(?,?,?)",
                   (lafz_id,item.arabic,lafz_id))
        existing=db.execute("SELECT COUNT(*) FROM senses WHERE lafz_id=?",(lafz_id,)).fetchone()[0]
        if existing and existing!=len(item.meanings):
            raise StoreError("lexeme version conflict; never overwrite established senses")
        for m in item.meanings:
            sources=[dict(source_id=d.source_id,edition=d.edition_or_url,
                locator=d.locator,quote_sha256=d.quote_sha256) for d in m.dalil]
            db.execute("INSERT OR IGNORE INTO senses VALUES(?,?,?,?,?,?)",
                (lafz_id,m.sense_id,m.sharh_ar,
                 json.dumps(m.qarinah,ensure_ascii=False),m.hukm.value,
                 json.dumps(sources,ensure_ascii=False)))
            db.execute("INSERT OR IGNORE INTO translations VALUES(?,?,?,?)",
                       (lafz_id,m.sense_id,m.language,m.translation))
    return lafz_id

def save_web_claim(db: sqlite3.Connection, item: WebClaim) -> str:
    record=index_claim(item)
    with db:
        db.execute("INSERT OR IGNORE INTO web_claims VALUES(?,?,?,?,?,?)",
            (record["claim_sha256"],item.url,item.fetched_at_utc,
             item.statement_ar,item.hukm.value,
             json.dumps(item.independent_evidence,ensure_ascii=False)))
    return record["claim_sha256"]

def save_model_error(db: sqlite3.Connection, item: RawiLikeAudit) -> str:
    if type(item) is not RawiLikeAudit: raise StoreError("invalid review record")
    body=json.dumps(vars(item),default=lambda v:v.value,sort_keys=True,ensure_ascii=False)
    event_id=sha256(body.encode("utf-8")).hexdigest()
    with db:
        db.execute("INSERT OR IGNORE INTO reviewer_audit VALUES(?,?,?,?,?,?,?,?)",
            (event_id,item.model_id,item.question_id,item.claimed_sense_id,
             item.evidence_digest,item.state.value,item.correction,item.independent_review_ref))
    return event_id

def snapshot(db: sqlite3.Connection) -> dict:
    return {table:db.execute("SELECT COUNT(*) FROM "+table).fetchone()[0]
      for table in ("lexemes","senses","translations","web_claims","reviewer_audit")}
