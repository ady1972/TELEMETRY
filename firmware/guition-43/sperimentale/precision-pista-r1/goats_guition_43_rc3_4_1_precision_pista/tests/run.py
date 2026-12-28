#!/usr/bin/env python3
"""Host checks for PRECISION PISTA R1. Pass the original DIAG1 ZIP; requires Python 3 and g++."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import struct
import sys
import zlib
import zipfile

D = Path(__file__).resolve().parents[1]
with zipfile.ZipFile(sys.argv[1]) as archive:
    base = 'goats_guition_43_rc3_4_1_diag1'
    baseline = archive.read(f'{base}/goats_laptimer.h').decode()
    for name in archive.namelist():
        path = Path(name)
        if path.parent.name == base and path.suffix == '.h' and path.name not in {
            'goats_diag_manifest.h', 'goats_laptimer.h', 'goats_timing_diag.h',
            'goats_timing_diag_sd.h', 'goats_pipeline.h'
        }:
            assert archive.read(name) == (D / path.name).read_bytes(), path.name
    original = archive.read(f'{base}.yaml').decode()
diagnostic = D.with_suffix('.yaml').read_text()
for a, b in [('substitutions:', '  includes:'), ('esp32:', 'psram:'), ('uart:', '# ============================================================')]:
    def section(text):
        return text.split(a, 1)[1].split(b, 1)[0]
    assert section(original) == section(diagnostic), (a, 'identity/hardware changed')
assert 'PRECISION PISTA R1 - NON VALIDATO PER GARA' in diagnostic
manifest = json.loads((D / 'SOURCE_MANIFEST.json').read_text())
for name, digest in manifest['files'].items():
    path = D.with_suffix('.yaml') if name.endswith('.yaml') else D / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, ('stale source manifest', name)
spec = importlib.util.spec_from_file_location('decode_diag', D / 'tools/decode_diag.py')
decoder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decoder)

with tempfile.TemporaryDirectory(prefix='goats-diag1-') as name:
    tmp = Path(name)
    (tmp / 'baseline_laptimer.h').write_text(baseline)
    for source in ['test_engine.cpp', 'test_writer.cpp', 'test_precision.cpp']:
        exe = tmp / source.removesuffix('.cpp')
        subprocess.run(['g++', '-std=c++17', '-Wall', '-Wextra', '-Wno-misleading-indentation',
                        '-Wno-unused-variable', '-I', str(D), '-I', str(D / 'tests/stubs'), '-I', str(tmp),
                        str(D / 'tests' / source), '-o', str(exe)], check=True)
        subprocess.run([str(exe)] + ([str(tmp / 'fixture.bin')] if source == 'test_engine.cpp' else []), check=True)
    report = decoder.decode(tmp / 'fixture.bin', tmp / 'decoded')
    assert report['sequence_missing'] == 0 and report['clean_end']
    assert report['diagnostic_stream_complete'] and report['pvt_checksum_failures'] == 1
    assert report['events'] == 4 and report['last_counters']['dropped'] == 0
    assert report['source_sha256'] == manifest['source_sha256']
    rows = list(csv.DictReader((tmp / 'decoded/events.csv').open()))
    assert abs(float(rows[0]['alpha']) - .25) < 1e-8
    assert abs(float(rows[0]['gnss_linear_ms']) - 10) < 1e-6
    assert rows[-1]['baseline_duration_ms'] == '9120'
    assert abs(float(rows[-1]['gnss_linear_ms']) - 9020) < 1e-6
    assert float(rows[-1]['gnss_sample_lap_ms']) == 9000
    assert abs(float(rows[-1]['gnss_linear_lap_ms']) - 9010) < 1e-6
    samples = list(csv.DictReader((tmp / 'decoded/samples.csv').open()))
    assert any(row['checksum_ok'] == '0' and row['queue_result'] == '1' for row in samples)
    assert samples[-1]['raw_length'] == '250' and samples[-1]['raw_complete'] == '1'
    assert len(samples[-1]['raw_payload_hex']) == 500
    raw = (tmp / 'fixture.bin').read_bytes()
    (tmp / 'truncated.bin').write_bytes(raw[:-19])
    partial = decoder.decode(tmp / 'truncated.bin', tmp / 'partial')
    assert partial['truncated_tail_bytes'] == 109 and not partial['clean_end']
    assert not partial['diagnostic_stream_complete']
    (tmp / 'lost.bin').write_bytes(raw[:128] + raw[256:])
    lost = decoder.decode(tmp / 'lost.bin', tmp / 'lost')
    assert lost['sequence_missing'] == 1 and not lost['diagnostic_stream_complete']
    damaged = bytearray(raw);damaged[28] ^= 1
    (tmp / 'damaged.bin').write_bytes(damaged)
    try:
        decoder.decode(tmp / 'damaged.bin', tmp / 'damaged')
    except ValueError:
        pass
    else:
        raise AssertionError('CRC error silently accepted')
    damaged_tail = bytearray(raw)
    damaged_tail[-1] ^= 1
    (tmp / 'damaged_tail.bin').write_bytes(damaged_tail)
    recovered = decoder.decode(tmp / 'damaged_tail.bin', tmp / 'recovered', recover_tail=True)
    assert recovered['corrupt_tail_records'] == 1 and not recovered['clean_end']
    assert recovered['records'] == report['records'] - 1
    clock = decoder.Epochs()
    assert clock.observe(604799960)[0] == 0
    assert clock.observe(0)[0] == 40
    assert clock.observe(0)[1] == 'duplicate'
    assert clock.observe(604799960)[1] == 'backward_or_reset'
    assert clock.observe(40)[0] == 80
    assert clock.observe(96000)[1] == 'backward_or_reset'
    assert clock.observe(96040) == (40, 'ok')
    comparison = list(csv.DictReader((tmp / 'decoded/comparison.csv').open()))
    assert len(comparison) == 1 and comparison[0]['a_ms'] == '9120'
    assert float(comparison[0]['b_ms']) == 9000
    assert abs(float(comparison[0]['c_ms']) - 9010) < .001
    for method in ('a', 'b', 'c'):
        sectors = sum(float(comparison[0][f's{sector}_{method}_ms']) for sector in (1, 2, 3))
        assert abs(sectors - float(comparison[0][f'{method}_ms'])) < .001
    (tmp / 'part1.bin').write_bytes(raw[:512])
    (tmp / 'part2.bin').write_bytes(raw[512:])
    joined = decoder.decode([tmp / 'part1.bin', tmp / 'part2.bin'], tmp / 'joined')
    assert joined == report
    # Omit the full PVT records around the finish. Embedded crossing samples
    # and firmware timings must survive independently of the raw trace.
    finish_frames = {int(rows[-1]['source']), int(rows[-1]['previous'])}
    slim = bytearray()
    for offset in range(0, len(raw), 128):
        record = bytearray(raw[offset:offset + 128])
        kind, _, _, frame = struct.unpack_from('<HHII', record, 4)
        if frame in finish_frames and kind in (2, 13):
            continue
        if kind == 12:
            struct.pack_into('<I', record, 24 + 64, 2)
        struct.pack_into('<I', record, 8, len(slim) // 128 + 1)
        struct.pack_into('<I', record, 124, zlib.crc32(record[:124]))
        slim.extend(record)
    (tmp / 'slim.bin').write_bytes(slim)
    reduced = decoder.decode(tmp / 'slim.bin', tmp / 'slim')
    assert reduced['record_sequence_intact'] and not reduced['diagnostic_stream_complete']
    finish = list(csv.DictReader((tmp / 'slim/events.csv').open()))[-1]
    assert finish['comparison_status'] == 'crossing_snapshot_only'
    assert finish['previous_itow_ms'] == '10000' and finish['current_itow_ms'] == '10040'
    reduced_lap = list(csv.DictReader((tmp / 'slim/comparison.csv').open()))[0]
    assert reduced_lap['s3_sv'] == '12' and reduced_lap['s3_hdop'] == '1.25'
    assert all(reduced_lap[f'{m}_ms'] == comparison[0][f'{m}_ms'] for m in 'abc')

print('PASS: unchanged identity/USB/BLE/base files; decoder timestamps, bad frames, CRC, truncated log, weekly rollover')
