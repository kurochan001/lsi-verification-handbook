#!/usr/bin/env python3
"""Explicitly download the unmodified Accellera UVM 2020-3.2 reference library."""
import argparse
import hashlib
from pathlib import Path
import tarfile
import tempfile
import urllib.request
URL='https://www.accellera.org/images/downloads/standards/uvm/1800.2-2020.3.2%20Release.gz'
SHA256='4664ac015f23c72106dd785906aa874d70932ea63f74b85de1e32fa5339c15eb'
def describe(content,source):
    """Explain a rejected archive: its hash, size and how it begins (an HTML page, for example)."""
    head=content[:16]
    kind='gzip' if head[:2]==b'\x1f\x8b' else 'html' if head.lstrip()[:1]==b'<' else 'other'
    return f'{source} SHA256 mismatch: got {hashlib.sha256(content).hexdigest()}, {len(content)} bytes, starts as {kind} {head!r}; expected {SHA256}'
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--archive',type=Path,help='use an archive downloaded beforehand; its SHA-256 is still required to match')
    a=p.parse_args()
    if a.out.exists():p.error('output exists; choose a new directory')
    with tempfile.TemporaryDirectory() as tmp:
        archive=Path(tmp)/'uvm.tar.gz'
        if a.archive is not None:content=a.archive.read_bytes();origin="archive"
        else:
            with urllib.request.urlopen(URL,timeout=60) as response:
                content=response.read();origin=f"download (HTTP {response.status}, {response.headers.get('Content-Type')})"
        if hashlib.sha256(content).hexdigest()!=SHA256:raise ValueError(describe(content,origin))
        archive.write_bytes(content)
        # extract only regular files/directories and check paths, compatible with Python 3.10+.
        with tarfile.open(archive) as source:
            members=source.getmembers()
            for item in members:
                relative=Path(item.name)
                if relative.is_absolute() or '..' in relative.parts or not (item.isfile() or item.isdir()):raise ValueError('unsafe archive member')
            a.out.mkdir(parents=True,exist_ok=False)
            for item in members:
                destination=a.out/item.name
                if item.isdir():destination.mkdir(parents=True,exist_ok=True)
                else:
                    destination.parent.mkdir(parents=True,exist_ok=True)
                    with source.extractfile(item) as content:destination.write_bytes(content.read())
    print('UVM_HOME:',a.out.resolve()/'1800.2-2020.3.2');print('Archive SHA256:',SHA256)
if __name__=='__main__':main()
