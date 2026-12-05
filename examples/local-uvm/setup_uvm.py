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
def download():
    """Download the pinned archive and return its bytes only if the SHA-256 matches."""
    with urllib.request.urlopen(URL,timeout=60) as response:
        content=response.read();origin=f"download (HTTP {response.status}, {response.headers.get('Content-Type')})"
    if hashlib.sha256(content).hexdigest()!=SHA256:raise ValueError(describe(content,origin))
    return content
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path)
    p.add_argument('--archive',type=Path,help='use an archive downloaded beforehand; its SHA-256 is still required to match')
    p.add_argument('--fetch',type=Path,help='only download the archive, check its SHA-256 and write it to this new file, for example to keep it in a CI cache')
    a=p.parse_args()
    if (a.out is None)==(a.fetch is None):p.error('give either --out or --fetch')
    if a.fetch is not None:
        if a.archive is not None:p.error('--fetch downloads the archive; do not give --archive')
        if a.fetch.exists():p.error('archive exists; choose a new file')
        content=download();a.fetch.parent.mkdir(parents=True,exist_ok=True);a.fetch.write_bytes(content)
        print('Archive:',a.fetch.resolve());print('Archive SHA256:',SHA256);return
    if a.out.exists():p.error('output exists; choose a new directory')
    with tempfile.TemporaryDirectory() as tmp:
        archive=Path(tmp)/'uvm.tar.gz'
        if a.archive is not None:
            content=a.archive.read_bytes()
            if hashlib.sha256(content).hexdigest()!=SHA256:raise ValueError(describe(content,"archive"))
        else:content=download()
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
