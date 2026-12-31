"""Bounded Linux client. Use one object per trusted workspace and user."""
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import tempfile
import time


class Session:
    """Sequential replacement calculations. A failed exchange retires the worker."""
    def __init__(self, executable):
        self.directory = tempfile.TemporaryDirectory()
        self.remaining = 64
        try:
            self.worker = subprocess.Popen(
                [Path(executable).resolve(strict=True), '--isolate', '--heap-bytes', '67108864',
                 '--depth', '128', '--output-bytes', '4194304', '--stream', '--', 'session', '--json'],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                env={'RAYON_NUM_THREADS': '1', 'PATH': '', 'HOME': self.directory.name,
                     'TMPDIR': self.directory.name}, cwd=self.directory.name, start_new_session=True)
            for pipe in (self.worker.stdin, self.worker.stdout):
                os.set_blocking(pipe.fileno(), False)
        except BaseException:
            self.close()
            raise

    def close(self):
        self.remaining = 0
        p = getattr(self, 'worker', None)
        if p:
            p.stdin.close()
            try:
                p.wait(timeout=0.25)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                p.wait()
            p.stdout.close()
            self.worker = None
        self.directory.cleanup()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def replace(self, source):
        if not self.remaining:
            raise RuntimeError('Start a new session')
        if not isinstance(source, str) or len(source) > 65536:
            raise ValueError('Invalid calculation')
        frame = json.dumps({'op': 'replace', 'source': source}, separators=(',', ':')).encode()+b'\n'
        if len(frame) > 65536:
            raise ValueError('Request exceeds 64 KiB')
        self.remaining -= 1
        reader, writer = self.worker.stdout.fileno(), self.worker.stdin.fileno()
        deadline = time.monotonic()+5
        response = bytearray()
        try:
            while frame or not response.endswith(b'\n'):
                left = deadline-time.monotonic()
                if left <= 0:
                    raise TimeoutError('Session deadline')
                reads, writes, _ = select.select([reader], [writer] if frame else [], [], left)
                if writes:
                    frame = frame[os.write(writer, frame):]
                if reads:
                    chunk = os.read(reader, 65536)
                    if not chunk or len(response)+len(chunk) > 1048576:
                        raise RuntimeError('Session closed or reply exceeded 1 MiB')
                    response.extend(chunk)
            return json.loads(response)
        except BaseException:
            self.close()
            raise
