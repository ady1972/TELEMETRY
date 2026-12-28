#!/usr/bin/env python3
"""Decode DIAG1, PRECISION DIAG2 and DIAG3 logs and export timing comparisons.

No device connection and no modification of firmware, tracks or source logs.
This does not simulate a different crossing detector or establish timing truth.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import struct
import zlib

SIZE = 128
WEEK = 604800000
TYPE = {1: 'START', 2: 'PVT', 3: 'BAD_PVT', 4: 'QUEUE', 5: 'CONSUME',
        6: 'EVENT', 7: 'TRACK', 8: 'SECTOR', 9: 'RESET', 10: 'CLEAR',
        11: 'STATS', 12: 'END', 13: 'RX_META', 14: 'CONTINUATION', 15: 'CONFIG', 16: 'ENGINE_STATE', 17: 'BUILD_INFO', 18: 'PRECISION'}
OUTCOME = {1: 'split', 2: 'start_lap', 3: 'complete_lap', 4: 'short_lap'}


def u32(data, at=0):
    return struct.unpack_from('<I', data, at)[0]


def file_records(path, report, sequence, recover_tail):
    with path.open('rb') as stream:
        while raw := stream.read(SIZE):
            if len(raw) != SIZE:
                report['truncated_tail_bytes'] += len(raw)
                return
            if raw[:4] != b'GTD1' or zlib.crc32(raw[:124]) != u32(raw, 124):
                bad_offset = stream.tell() - SIZE
                if recover_tail:
                    tail = stream.read(SIZE)
                    if len(tail) < SIZE:
                        report['corrupt_tail_records'] += 1
                        report['truncated_tail_bytes'] += len(tail)
                        return
                raise ValueError(f'{path}: corrupt record at byte {bad_offset}; CRC/magic mismatch')
            kind, length, seq, source, at = struct.unpack_from('<HHIIQ', raw, 4)
            if length > 100 or seq <= sequence[0]:
                raise ValueError('Invalid record length or non-increasing sequence')
            report['sequence_missing'] += seq - sequence[0] - 1
            sequence[0] = seq
            report['records'] += 1
            yield kind, source, at, raw[24:24 + length]


def records(paths, report, recover_tail):
    sequence = [0]
    for index, path in enumerate(paths):
        yield from file_records(path, report, sequence, recover_tail and index == len(paths) - 1)


class Epochs:
    def __init__(self):
        self.last = None
        self.elapsed = 0
        self.domain = 0

    def observe(self, itow):
        if itow >= WEEK:
            return None, 'invalid_itow'
        if self.last is None:
            self.last = itow
            return 0, 'first'
        step = (itow - self.last) % WEEK
        if step == 0:
            return self.elapsed, 'duplicate'
        rollover = self.last >= WEEK - 1000 and itow < 1000 and step <= 1000
        if (itow < self.last and not rollover) or step > 10000:
            self.last = itow
            self.elapsed = 0
            self.domain += 1
            return None, 'backward_or_reset'
        self.last = itow
        self.elapsed += step
        return self.elapsed, 'gap' if step > 40 else ('ok' if step == 40 else 'irregular_step')


def write_csv(path, rows, empty_fields):
    fields = list(dict.fromkeys(key for row in rows for key in row)) or empty_fields
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def decode(path, out, recover_tail=False):
    out.mkdir(parents=True, exist_ok=True)
    report = dict(records=0, sequence_missing=0, truncated_tail_bytes=0,
                  clean_end=False, corrupt_tail_records=0, diagnostic='DIAG1', uart_overflow='unavailable')
    frames, queue, consumed, events, timeline = {}, {}, {}, [], []
    comparisons = []
    sectors = {}
    paths = [path] if isinstance(path, Path) else path
    for kind, source, at, payload in records(paths, report, recover_tail):
        report['clean_end'] = kind == 12
        timeline.append(dict(type=TYPE.get(kind, f'UNKNOWN_{kind}'), source=source,
                             esp_us=at, payload_hex=payload.hex()))
        if kind == 1:
            report['base_commit'] = payload[:40].decode('ascii', errors='replace')
            report['build_label'] = payload[40:].decode('ascii', errors='replace')
            for label in ('PRECISION DIAG2', 'PRECISION DIAG3', 'PRECISION PISTA R1'):
                if label in report['build_label']:
                    report['diagnostic'] = label
        elif kind == 17:
            report['source_sha256'] = payload.decode('ascii', errors='replace')
        elif kind == 13:
            length = struct.unpack_from('<H', payload)[0]
            frames[source] = dict(length=length, checksum=bool(payload[2]), at=at,
                                  raw=bytearray(), first=False)
        elif kind in (2, 3, 14):
            frame = frames.get(source)
            if frame is not None:
                if kind in (2, 3):
                    frame['first'] = True
                frame['raw'].extend(payload)
        elif kind == 4:
            queue[source] = dict(queue_result=payload[0], baseline_ms=u32(payload, 4),
                                 queued_itow=u32(payload, 8), queue_depth=u32(payload, 12))
        elif kind == 5:
            consumed[source] = dict(consume_us=at, flags=payload[8], sample_ms=u32(payload),
                                    consume_itow=u32(payload, 4))
        elif kind == 6:
            line = struct.unpack_from('<H', payload)[0]
            events.append(dict(source=source, previous=u32(payload, 16), line=line,
                               outcome=OUTCOME.get(payload[2], str(payload[2])),
                               baseline_ms=u32(payload, 4), baseline_duration_ms=u32(payload, 8),
                               lap=u32(payload, 12), coords=struct.unpack_from('<dddd', payload, 24),
                               event_esp_us=at))
            if len(payload) >= 88:
                for prefix, offset in (('previous', 56), ('current', 72)):
                    itow, ms, hdop, sv, flags, present = struct.unpack_from('<IIfBBB', payload, offset)
                    if present:
                        events[-1].update({f'{prefix}_itow_ms': itow, f'{prefix}_ms': ms,
                            f'{prefix}_hdop': hdop if math.isfinite(hdop) else '',
                            f'{prefix}_sv': sv, f'{prefix}_fix': int(bool(flags & 4))})
        elif kind in (11, 12):
            names = ('attempted_before_record', 'dropped', 'frames', 'queue_depth', 'queue_high_water',
                     'written_before_record', 'write_max_us', 'sync_max_us', 'observer_max_us',
                     'parser_max_us', 'storage_max_us', 'uart_errors_raw')
            report['last_counters'] = dict(zip(names, struct.unpack_from('<12I', payload)))
            if len(payload) >= 68:
                shed = ('shed_engine_state', 'shed_aux_records', 'shed_raw_frames')
                report['last_counters'].update(zip(shed, struct.unpack_from('<3I', payload, 56)))
            if kind == 12:
                report['clean_end'] = True
                report['end_reason'] = {0: 'unspecified', 1: 'filesystem_release', 2: 'size_limit'}.get(u32(payload, 48), 'unknown')
                report['bytes_written_before_end'] = u32(payload, 52)

    epoch = Epochs()
    frame_rows = []
    previous_frame = None
    for source, frame in frames.items():
        raw = bytes(frame['raw'])
        complete = frame['first'] and len(raw) == frame['length']
        row = dict(frame_seq=source, esp_decode_us=frame['at'], checksum_ok=int(frame['checksum']),
                   raw_complete=int(complete), raw_length=frame['length'], raw_payload_hex=raw.hex())
        if complete and frame['checksum'] and len(raw) >= 92:
            itow = u32(raw)
            elapsed, status = epoch.observe(itow)
            if (report['diagnostic'] in ('PRECISION DIAG3', 'PRECISION PISTA R1') and previous_frame is not None
                    and source != previous_frame + 1):
                status = 'raw_trace_gap'
            previous_frame = source
            row.update(itow_ms=itow, gnss_ms=elapsed, epoch_status=status, epoch_domain=epoch.domain, fixType=raw[20],
                       flags=raw[21], flags2=raw[22], flags3_raw=struct.unpack_from('<H', raw, 78)[0],
                       numSV=raw[23], lon_e7=struct.unpack_from('<i', raw, 24)[0],
                       lat_e7=struct.unpack_from('<i', raw, 28)[0], hAcc_mm=u32(raw, 40),
                       velN_mm_s=struct.unpack_from('<i', raw, 48)[0],
                       velE_mm_s=struct.unpack_from('<i', raw, 52)[0],
                       gSpeed_mm_s=struct.unpack_from('<i', raw, 60)[0],
                       headMot_e5_deg=struct.unpack_from('<i', raw, 64)[0],
                       sAcc_mm_s=u32(raw, 68), headAcc_e5_deg=u32(raw, 72))
        row.update(queue.get(source, {}))
        row.update(consumed.get(source, {}))
        frame['decoded'] = row
        frame_rows.append(row)

    # Track snapshots contain exact double coordinates. Reconstruct the active
    # snapshot in timeline order rather than assuming a single track per file.
    active = None
    event_at = 0
    event_rows = []
    last_finish = last_boundary = (None, None, None)
    for record in timeline:
        payload = bytes.fromhex(record['payload_hex'])
        if record['type'] == 'RESET':
            last_finish = last_boundary = (None, None, None)
            sectors = {}
        elif record['type'] == 'TRACK':
            active = None
            if payload[4]:
                active = dict(revision=u32(payload), direction=payload[5],
                              finish=struct.unpack_from('<dddd', payload, 12), sectors={})
        elif record['type'] == 'SECTOR' and active is not None:
            line = struct.unpack_from('<H', payload, 4)[0]
            active['sectors'][line] = struct.unpack_from('<dddd', payload, 8)
        elif record['type'] == 'PRECISION':
            sector, outcome, lap, a_sector, a_lap, b_s, c_s, b_lap, c_lap, missing = (
                struct.unpack('<HBxIII4dI', payload))
            quality = frames.get(record['source'], {}).get('decoded', {})
            crossing = event_rows[-1] if event_rows and event_rows[-1]['source'] == record['source'] else {}
            values = dict(a_ms=a_sector, b_ms=b_s, c_ms=c_s, fix=quality.get('fixType'),
                          sv=quality.get('numSV', crossing.get('current_sv')), hacc_mm=quality.get('hAcc_mm'))
            if 'current_fix' in crossing:
                values.update(fix_valid=crossing['current_fix'], hdop=crossing['current_hdop'])
            if outcome == 3 and active and sector != len(active['sectors']) + 1:
                sector_prefix = 'unsplit_finish_interval'
            else:
                sector_prefix = f's{sector}'
            sectors.update({f'{sector_prefix}_{key}': value if not isinstance(value, float) or
                            math.isfinite(value) else '' for key, value in values.items()})
            if outcome == 3:
                b_valid, c_valid = math.isfinite(b_lap), math.isfinite(c_lap)
                comparisons.append(dict(lap=lap, a_ms=a_lap, b_ms=b_lap if b_valid else '',
                    c_ms=c_lap if c_valid else '', b_minus_a_ms=b_lap-a_lap if b_valid else '',
                    c_minus_a_ms=c_lap-a_lap if c_valid else '',
                    c_minus_b_ms=c_lap-b_lap if b_valid and c_valid else '',
                    b_valid=int(b_valid), c_valid=int(c_valid),
                    missing_samples=missing if missing != 0xffffffff else '', **sectors))
                sectors = {}
        elif record['type'] == 'EVENT':
            event = events[event_at]
            event_at += 1
            row = {k: v for k, v in event.items() if k != 'coords'}
            current = frames.get(event['source'], {}).get('decoded', {})
            previous = frames.get(event['previous'], {}).get('decoded', {})
            line = None if active is None else (active['finish'] if event['line'] == 0
                                               else active['sectors'].get(event['line']))
            t0, t1 = previous.get('gnss_ms'), current.get('gnss_ms')
            row['comparison_status'] = 'missing_frame_or_track'
            domain = current.get('epoch_domain')
            captured_pair = t0 is not None and t1 is not None and domain == previous.get('epoch_domain')
            if not captured_pair and 'previous_itow_ms' in row and 'current_itow_ms' in row:
                row['gnss_gap_ms'] = (row['current_itow_ms'] - row['previous_itow_ms']) % WEEK
                row['comparison_status'] = 'crossing_snapshot_only'
            if line is not None and captured_pair:
                a, b, c, d = line
                lat0, lon0, lat1, lon1 = event['coords']
                dx, dy = d - b, c - a
                side0 = dx * (lat0 - a) - dy * (lon0 - b)
                side1 = dx * (lat1 - a) - dy * (lon1 - b)
                denom = side0 - side1
                row['gnss_sample_ms'] = t1
                row['gnss_gap_ms'] = t1 - t0
                if denom and 0 <= (alpha := side0 / denom) <= 1 and 0 < t1 - t0 <= 200:
                    row.update(alpha=alpha, gnss_linear_ms=t0 + alpha * (t1 - t0),
                               comparison_status='same_event_estimate')
                    row['gnss_sample_minus_linear_ms'] = t1 - row['gnss_linear_ms']
                else:
                    row['comparison_status'] = 'degenerate_or_gap_over_200ms'
            pair = (row.get('gnss_sample_ms'), row.get('gnss_linear_ms'), domain)
            def durations(prior, label):
                for method, now, then in zip(('gnss_sample', 'gnss_linear'), pair, prior):
                    if now is not None and then is not None and pair[2] == prior[2]:
                        row[f'{method}_{label}_ms'] = now - then
            if event['outcome'] == 'start_lap':
                last_finish = last_boundary = pair
            elif event['outcome'] == 'split':
                durations(last_boundary, 'sector')
                last_boundary = pair
            elif event['outcome'] == 'complete_lap':
                durations(last_finish, 'lap')
                durations(last_boundary, 'sector')
                for method in ('gnss_sample', 'gnss_linear'):
                    if f'{method}_lap_ms' in row:
                        row[f'baseline_minus_{method}_lap_ms'] = event['baseline_duration_ms'] - row[f'{method}_lap_ms']
                last_finish = last_boundary = pair
            row['log_missing_records'] = report['sequence_missing']
            event_rows.append(row)

    if report['corrupt_tail_records'] or report['truncated_tail_bytes']:
        report['clean_end'] = False
    report['events'] = len(events)
    report['frames_captured'] = len(frames)
    report['pvt_checksum_failures'] = sum(not f['checksum'] for f in frames.values())
    report['gnss_gap_events'] = sum(r.get('epoch_status') == 'gap' for r in frame_rows)
    report['backward_or_reset_events'] = sum(r.get('epoch_status') == 'backward_or_reset' for r in frame_rows)
    counters = report.get('last_counters', {})
    report['diagnostic_stream_complete'] = bool(
        report['clean_end'] and not report['sequence_missing'] and not report['truncated_tail_bytes']
        and report.get('last_counters', {}).get('dropped') == 0 and report.get('source_sha256')
        and not any(counters.get(key, 0) for key in ('shed_engine_state', 'shed_aux_records', 'shed_raw_frames'))
        and all(r['raw_complete'] for r in frame_rows))
    if report['diagnostic'] in ('PRECISION DIAG3', 'PRECISION PISTA R1'):
        report['raw_trace_gap_events'] = sum(r.get('epoch_status') == 'raw_trace_gap' for r in frame_rows)
        report['record_sequence_intact'] = bool(report['clean_end'] and not report['sequence_missing']
            and counters.get('dropped') == 0 and report.get('source_sha256'))
    report['warning'] = ('Stime sugli stessi eventi della baseline: non un nuovo rilevatore, '
                         'non accuratezza assoluta. La soglia offline di 200 ms e prudenziale, '
                         'non validata. Eventuali perdite del log rendono incompleto il confronto.')
    write_csv(out / 'samples.csv', frame_rows, ['frame_seq'])
    write_csv(out / 'events.csv', event_rows, ['source', 'outcome'])
    write_csv(out / 'comparison.csv', comparisons, ['lap', 'a_ms', 'b_ms', 'c_ms'])
    with (out / 'records.jsonl').open('w', encoding='utf-8') as stream:
        for item in timeline:
            stream.write(json.dumps(item) + '\n')
    (out / 'summary.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path, nargs='+', help='Log files in sequence order, from one boot')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--recover-tail', action='store_true',
                        help='Recover the valid prefix if the last record has a bad CRC/magic')
    args = parser.parse_args()
    # Protect the input even if it happens to be named like an output artifact.
    if {path.resolve() for path in args.log} & {(args.out / n).resolve() for n in
                              ('samples.csv', 'events.csv', 'comparison.csv', 'records.jsonl', 'summary.json')}:
        parser.error('Output directory would overwrite the source log')
    try:
        report = decode(args.log, args.out, args.recover_tail)
    except (OSError, ValueError, struct.error) as error:
        parser.exit(1, f'GOATS DIAG: {error}\n')
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
