"""Single-writer synthetic publication protocol for fault experiments.

This is a candidate for the PoC, not a production persistence or authorization layer.
"""
import hashlib
import json
import os
import sqlite3
import tempfile
from pathlib import Path


class ProtocolError(Exception):
    pass


class InjectedCrash(Exception):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


class Ledger:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.snapshots = self.root / 'snapshots'
        self.snapshots.mkdir(exist_ok=True)
        db_path = self.root / 'ledger.sqlite'
        existing = db_path.exists()
        self.db = sqlite3.connect(db_path)
        self.db.execute('PRAGMA synchronous=FULL')
        if existing:
            tables = {row[0] for row in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {'meta', 'intents', 'receipts'}.issubset(tables):
                self.db.close()
                raise ProtocolError('uncertain ledger recovery: missing protected table')
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS intents (key TEXT PRIMARY KEY, request_digest TEXT NOT NULL,
                prior TEXT NOT NULL, next TEXT NOT NULL, payload TEXT NOT NULL, epoch INTEGER NOT NULL,
                state TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS receipts (key TEXT PRIMARY KEY, request_digest TEXT NOT NULL,
                snapshot TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS projection (snapshot TEXT PRIMARY KEY, content TEXT NOT NULL);
        ''')
        if existing:
            meta = dict(self.db.execute('SELECT key,value FROM meta'))
            if not {'epoch', 'controller', 'pointer', 'terminal'}.issubset(meta) or not meta['epoch'].isdigit() or meta['terminal'] not in {'true', 'false'} or not meta['pointer']:
                self.db.close()
                raise ProtocolError('uncertain ledger recovery: missing or invalid metadata')
        else:
            with self.db:
                self.db.execute("INSERT INTO meta VALUES ('epoch','0')")
                self.db.execute("INSERT INTO meta VALUES ('controller','')")
                self.db.execute("INSERT INTO meta VALUES ('pointer','GENESIS')")
                self.db.execute("INSERT INTO meta VALUES ('terminal','false')")

    def close(self):
        self.db.close()

    def get(self, key):
        row = self.db.execute('SELECT value FROM meta WHERE key=?', (key,)).fetchone()
        if row is None:
            raise ProtocolError('missing ledger metadata')
        return row[0]

    def set(self, key, value):
        self.db.execute('UPDATE meta SET value=? WHERE key=?', (str(value), key))

    def admit(self, controller, replace=False):
        with self.db:
            if self.get('terminal') == 'true':
                raise ProtocolError('terminal bid')
            if self.get('controller') and not replace:
                raise ProtocolError('controller already admitted')
            epoch = int(self.get('epoch')) + 1
            self.set('epoch', epoch)
            self.set('controller', controller)
        return epoch

    def terminate(self, controller, epoch):
        with self.db:
            self.check_controller(controller, epoch)
            self.set('terminal', 'true')
            self.set('controller', '')

    def check_controller(self, controller, epoch):
        if self.get('terminal') == 'true' or self.get('controller') != controller or int(self.get('epoch')) != epoch:
            raise ProtocolError('controller fenced or terminal')

    def publish(self, controller, epoch, key, prior, document, crash=None):
        request = {'controller': controller, 'epoch': epoch, 'prior': prior, 'document': document}
        request_hash = digest(request)
        self.check_controller(controller, epoch)
        existing = self.db.execute('SELECT request_digest,snapshot FROM receipts WHERE key=?', (key,)).fetchone()
        if existing:
            if existing[0] != request_hash:
                raise ProtocolError('idempotency key conflict')
            self.read_current(existing[1])
            return existing[1]
        intent = self.db.execute('SELECT request_digest FROM intents WHERE key=?', (key,)).fetchone()
        if intent:
            if intent[0] != request_hash:
                raise ProtocolError('idempotency key conflict')
            self.recover(controller, epoch, key)
            return self.publish(controller, epoch, key, prior, document)
        if self.get('pointer') != prior:
            raise ProtocolError('stale base')
        next_id = digest(document)
        with self.db:
            self.db.execute('INSERT INTO intents VALUES (?,?,?,?,?,?,?)', (key, request_hash, prior, next_id, canonical(document).decode(), epoch, 'intent'))
        if crash == 'intent':
            raise InjectedCrash(crash)
        self._recover_intent(controller, epoch, key, crash)
        if crash == 'after_receipt':
            raise InjectedCrash(crash)
        return next_id

    def recover(self, controller, epoch, key):
        self.check_controller(controller, epoch)
        self._recover_intent(controller, epoch, key, None)

    def _recover_intent(self, controller, epoch, key, crash):
        row = self.db.execute('SELECT request_digest,prior,next,payload,epoch,state FROM intents WHERE key=?', (key,)).fetchone()
        if row is None:
            raise ProtocolError('missing intent')
        request_hash, prior, next_id, payload, intent_epoch, state = row
        if intent_epoch != epoch:
            raise ProtocolError('obsolete intent')
        document = json.loads(payload)
        if digest(document) != next_id:
            raise ProtocolError('corrupt intent')
        pointer = self.get('pointer')
        if pointer not in (prior, next_id):
            raise ProtocolError('uncertain recovery')
        path = self.snapshots / (next_id + '.json')
        if path.exists():
            if digest(json.loads(path.read_text())) != next_id:
                raise ProtocolError('corrupt snapshot')
        else:
            fd, temp = tempfile.mkstemp(dir=self.snapshots, prefix='.snapshot-')
            try:
                with os.fdopen(fd, 'wb') as stream:
                    stream.write(canonical(document))
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temp, path)
                dir_fd = os.open(self.snapshots, os.O_RDONLY)
                try:
                    os.fsync(dir_fd)
                finally:
                    os.close(dir_fd)
            finally:
                if os.path.exists(temp):
                    os.unlink(temp)
        with self.db:
            self.check_controller(controller, epoch)
            if self.get('pointer') not in (prior, next_id):
                raise ProtocolError('pointer changed')
            self.set('pointer', next_id)
            self.db.execute("UPDATE intents SET state='committed' WHERE key=?", (key,))
        if crash == 'pointer':
            raise InjectedCrash(crash)
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO projection VALUES (?,?)', (next_id, payload))
        if crash == 'index':
            raise InjectedCrash(crash)
        self.read_current(next_id)
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO receipts VALUES (?,?,?)', (key, request_hash, next_id))
            self.db.execute("UPDATE intents SET state='complete' WHERE key=?", (key,))

    def read_current(self, expected):
        if self.get('pointer') != expected:
            raise ProtocolError('stale snapshot')
        row = self.db.execute('SELECT content FROM projection WHERE snapshot=?', (expected,)).fetchone()
        if row is None or digest(json.loads(row[0])) != expected:
            raise ProtocolError('index mismatch')
        path = self.snapshots / (expected + '.json')
        if not path.exists() or digest(json.loads(path.read_text())) != expected:
            raise ProtocolError('snapshot mismatch')
        return json.loads(row[0])

    def rebuild_index(self):
        pointer = self.get('pointer')
        if pointer == 'GENESIS':
            return
        path = self.snapshots / (pointer + '.json')
        document = json.loads(path.read_text())
        if digest(document) != pointer:
            raise ProtocolError('snapshot mismatch')
        with self.db:
            self.db.execute('DELETE FROM projection')
            self.db.execute('INSERT INTO projection VALUES (?,?)', (pointer, canonical(document).decode()))
