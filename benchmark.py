"""Compare two BM25 field weights on the BEIR SciFact test split."""
import hashlib
from zipfile import ZipFile

SHA256 = "536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165"


def archive(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Archive checksum mismatch. Check the dataset path and version.")
    return ZipFile(path)
