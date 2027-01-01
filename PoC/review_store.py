"""Synthetic exact-candidate review state, not an authentication boundary."""
import hashlib
import json
import sqlite3
from pathlib import Path


class ReviewError(Exception):
    pass


def candidate_digest(content):
    return hashlib.sha256(json.dumps(content, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


class Reviews:
    def __init__(self, path):
        self.db = sqlite3.connect(Path(path))
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS candidate(id TEXT PRIMARY KEY, revision INTEGER NOT NULL,
                base TEXT NOT NULL, digest TEXT NOT NULL, content TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS request(id TEXT PRIMARY KEY, candidate_id TEXT NOT NULL,
                revision INTEGER NOT NULL, base TEXT NOT NULL, digest TEXT NOT NULL, dagu_run TEXT,
                state TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS decision(request_id TEXT PRIMARY KEY, actor TEXT NOT NULL,
                outcome TEXT NOT NULL, dagu_status TEXT NOT NULL);
        ''')

    def close(self):
        self.db.close()

    def stage(self, candidate_id, revision, base, content):
        encoded = json.dumps(content, sort_keys=True, separators=(',', ':'))
        hashed = candidate_digest(content)
        with self.db:
            old = self.db.execute('SELECT revision FROM candidate WHERE id=?', (candidate_id,)).fetchone()
            if old and revision != old[0] + 1 or not old and revision != 1:
                raise ReviewError('revision must advance exactly once')
            self.db.execute('INSERT OR REPLACE INTO candidate VALUES (?,?,?,?,?)', (candidate_id, revision, base, hashed, encoded))
            self.db.execute("UPDATE request SET state='superseded' WHERE candidate_id=? AND state='pending'", (candidate_id,))
        return hashed

    def request(self, request_id, candidate_id, revision, base, digest):
        candidate = self.db.execute('SELECT revision,base,digest FROM candidate WHERE id=?', (candidate_id,)).fetchone()
        if candidate != (revision, base, digest):
            raise ReviewError('candidate is stale')
        with self.db:
            try:
                self.db.execute("INSERT INTO request VALUES (?,?,?,?,?,NULL,'pending')", (request_id, candidate_id, revision, base, digest))
            except sqlite3.IntegrityError as exc:
                raise ReviewError('request id already exists') from exc

    def ensure_request(self, request_id, candidate_id, revision, base, digest):
        existing = self.db.execute('SELECT candidate_id,revision,base,digest,dagu_run,state FROM request WHERE id=?', (request_id,)).fetchone()
        if existing is None:
            self.request(request_id, candidate_id, revision, base, digest)
            return
        if existing != (candidate_id, revision, base, digest, None, 'pending'):
            raise ReviewError('request recovery conflict')

    def bind_run(self, request_id, run_id):
        with self.db:
            row = self.db.execute('SELECT dagu_run,state FROM request WHERE id=?', (request_id,)).fetchone()
            if row is None or row[1] != 'pending' or not run_id:
                raise ReviewError('request not pending')
            if row[0] not in (None, run_id):
                raise ReviewError('different review run already bound')
            self.db.execute('UPDATE request SET dagu_run=? WHERE id=?', (run_id, request_id))

    def reconcile(self, request_id, *, actor, actor_kind, outcome, dagu_run, dagu_status, current_base, review_iteration=0):
        expected = {'approved': 'succeeded', 'rejected': 'rejected', 'changes_requested': 'waiting'}
        if actor_kind != 'human' or not actor or expected.get(outcome) != dagu_status or (outcome == 'changes_requested' and (type(review_iteration) is not int or review_iteration < 1)):
            raise ReviewError('invalid synthetic authority or Dagu status')
        with self.db:
            row = self.db.execute('SELECT candidate_id,revision,base,digest,dagu_run,state FROM request WHERE id=?', (request_id,)).fetchone()
            if row is None:
                raise ReviewError('unknown request')
            candidate_id, revision, base, digest, bound_run, state = row
            current = self.db.execute('SELECT revision,base,digest FROM candidate WHERE id=?', (candidate_id,)).fetchone()
            if state != 'pending' or bound_run != dagu_run or current != (revision, base, digest) or current_base != base:
                raise ReviewError('stale, duplicate or unbound decision')
            self.db.execute('INSERT INTO decision VALUES (?,?,?,?)', (request_id, actor, outcome, dagu_status))
            self.db.execute('UPDATE request SET state=? WHERE id=?', (outcome, request_id))
