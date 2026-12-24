#!/usr/bin/env python3
"""Generate GNU C TTP configuration initializers from one input file (v5)."""
import argparse
from bisect import bisect_left
from collections import defaultdict
from itertools import groupby
from pathlib import Path
import re
import tempfile
from typing import NamedTuple

IDENT = r'[A-Za-z_][A-Za-z0-9_]*'
INPUT_NAME = re.compile(rf'({IDENT})_([0-9]+)\(([0-9]+)_([0-9]+)\)_input\.txt')
RECORD = re.compile(
    r'\s*([0-9]+)\s+(.+?)\s+([12])\s+\[([^\]]*)\]\s+(?:([0-9]+)\s+)?([0-9]+)\s*'
)
MAX_BOX_TEXT = 63
MAX_BOX_SLOTS = 16
MAX_SLOT_MESSAGES = 6
MAX_I32 = (1 << 31) - 1


class Message(NamedTuple):
    index: int
    node: str
    name: str
    direction: int
    slots: list[int]
    length: int

    def macro(self, local):
        direction = 'tx' if self.direction == 2 else 'rx'
        return f'hscom_{local}_{self.name}_{direction}_buf_addr'

    @property
    def data_num(self):
        return self.length if self.direction == 2 else self.length * len(self.slots)


class Slot(NamedTuple):
    total: int
    index: int
    round: int
    slot: int
    refs: list[int]


def dimensions(path):
    match = INPUT_NAME.fullmatch(path.name)
    if not match:
        raise ValueError('expected filename <node>_<slots>(<nodes>_<rounds>)_input.txt')
    local = match[1]
    slots, nodes, rounds = map(int, match.group(2, 3, 4))
    if not (0 < slots <= MAX_I32 and nodes > 0 and rounds > 0 and slots == nodes * rounds):
        raise ValueError('slot count must equal node count × round count, within int32')
    return local, slots, nodes, rounds


def read_messages(path, local, slot_count, node_count):
    messages = []
    groups = {}
    source = path.read_text(encoding='utf-8-sig')
    source = re.sub(r'/\*.*?\*/|//[^\n]*', lambda m: '\n' * m[0].count('\n'), source, flags=re.S)
    for number, line in enumerate(source.splitlines(), 1):
        if not line.strip():
            continue
        prefix = f'{path.name}:{number}'
        match = RECORD.fullmatch(line)
        if not match:
            raise ValueError(f'{prefix}: invalid message record')
        labels = match[2].split()
        if len(labels) == 1:
            labels = labels[0].split('_', 1)
        if len(labels) != 2:
            raise ValueError(f'{prefix}: expected node and message name')
        node, name = labels
        for label in labels:
            if len(label) > MAX_BOX_TEXT or not re.fullmatch(IDENT, label):
                raise ValueError(f'{prefix}: node and message name must be ASCII identifiers of at most 63 characters')
        index, direction, length = map(int, match.group(1, 3, 6))
        parts = match[4].split(',') if match[4].strip() else []
        if len(parts) > MAX_BOX_SLOTS:
            raise ValueError(f'{prefix}: at most 16 slots per message')
        if any(not re.fullmatch(r'[0-9]+', part.strip()) for part in parts):
            raise ValueError(f'{prefix}: slot list must contain nonnegative integers')
        slots = [int(part) for part in parts]
        if index >= node_count or len(set(slots)) != len(slots) or any(
            slot >= slot_count or slot % node_count != index for slot in slots
        ):
            raise ValueError(f'{prefix}: node index or slot list is invalid')
        if match[5] is not None and int(match[5]) != len(slots):
            raise ValueError(f'{prefix}: slot_num does not match the slot list')
        if direction != (2 if node == local else 1):
            raise ValueError(f'{prefix}: dir disagrees with the current node')
        if groups.setdefault(index, (node, direction)) != (node, direction):
            raise ValueError(f'{prefix}: messages in a node column must agree on node and direction')
        message = Message(index, node, name, direction, slots, length)
        if length > MAX_I32 or message.data_num > MAX_I32:
            raise ValueError(f'{prefix}: len or data_num exceeds int32')
        messages.append(message)
    if not messages:
        raise ValueError(f'{path.name}: no messages')
    if sum(direction == 2 for _, direction in groups.values()) > 1:
        raise ValueError(f'{path.name}: TX messages must use one node index')
    return messages


def slot_rows(groups, messages, order, node_count):
    for node_index in range(node_count):
        locations = defaultdict(list)
        for ref in groups.get(node_index, []):
            for slot in messages[order[ref]].slots:
                refs = locations[slot]
                if len(refs) == MAX_SLOT_MESSAGES:
                    raise ValueError(f'slot {slot}: at most 6 messages per slot')
                refs.append(ref)
        yield [
            Slot(len(locations), index, slot // node_count + 1, slot, locations[slot])
            for index, slot in enumerate(sorted(locations), 1)
        ]


def copy_row(row, direction, slot_count):
    deltas = (-2, -1) if direction == 2 else (0, 1)
    copies = [
        entry._replace(slot=(entry.slot + delta) % slot_count)
        for entry in row for delta in deltas
    ]
    return sorted(copies, key=lambda entry: entry.slot)


def index_row(row, direction, slot_count):
    first_at_slot = {}
    for index, entry in enumerate(row):
        first_at_slot.setdefault(entry.slot, index)
    slots = list(first_at_slot)
    if not slots:
        return [-1] * slot_count
    result = []
    for slot in range(slot_count):
        position = bisect_left(slots, slot)
        if slot in first_at_slot:
            result.append(256)
        else:
            neighbor = position % len(slots) if direction == 2 else position - 1
            result.append(first_at_slot[slots[neighbor]])
    return result


def generate(path):
    local, slot_count, node_count, rounds = dimensions(path)
    messages = read_messages(path, local, slot_count, node_count)
    macros = [message.macro(local) for message in messages]
    order = sorted(range(len(messages)), key=lambda box: (
        messages[box].index, macros[box], messages[box].length
    ))
    isr_indices = [0] * len(messages)
    for ref, box in enumerate(order):
        isr_indices[box] = ref
    groups = {
        index: list(refs)
        for index, refs in groupby(range(len(order)), key=lambda ref: messages[order[ref]].index)
    }
    slots = list(slot_rows(groups, messages, order, node_count))
    dirs = {index: messages[order[refs[0]]].direction for index, refs in groups.items()}
    framecopy = [copy_row(row, dirs.get(index), slot_count) for index, row in enumerate(slots)]

    def group_comment(index):
        refs = groups[index]
        message = messages[order[refs[0]]]
        direction = 'tx' if message.direction == 2 else f'rx {message.node}'
        return f'slot{index}: {local} {direction} {len(refs)} msgs'

    lines = [f'T_TTP_BOX {local}_box_cfg[{len(messages)}] =', '{']
    for box, message in enumerate(messages):
        if box and message.index != messages[box - 1].index:
            lines.append('')
        slot_list = ', '.join(map(str, message.slots))
        lines.append(f'    {{{message.index}, "{message.node}", "{message.name}", '
                     f'{message.direction}, {{{slot_list}}}, {len(message.slots)}, '
                     f'{message.length}, {isr_indices[box]}}},')
    isr_name = f'{local}_isr_cfg'
    lines.extend(['};', '', f'T_TTP_ISR {isr_name}[{len(order)}] =', '{'])
    for index, refs in groups.items():
        if refs[0]:
            lines.append('')
        lines.append(f'    /*{group_comment(index)}*/')
        for ref in refs:
            box = order[ref]
            message = messages[box]
            lines.append(f'    {{{message.direction}, {macros[box]}, {message.length}, '
                         f'{message.data_num}, {box}}},')
    lines.extend(['};', '', f'int {local}_isr_range[{node_count}][2] =', '{'])
    for index in range(node_count):
        refs = groups.get(index)
        lines.append(f'    {{{refs[0]}, {refs[-1]}}},' if refs else '    {},')
    lines.append('};')

    for suffix, rows, capacity in (
        ('slot_cfg', slots, rounds),
        ('framecopy_slot_cfg', framecopy, rounds * 2),
    ):
        lines.extend(['', f'T_TTP_SLOT {local}_{suffix}[{node_count}][{capacity}] =', '{'])
        for index, row in enumerate(rows):
            if index:
                lines.append('')
            if not row:
                lines.append('    {},')
                continue
            lines.append(f'    {{ /*{group_comment(index)} in total {row[0].total} rounds*/')
            for entry in row:
                pointers = ', '.join(f'&{isr_name}[{ref}]' for ref in entry.refs)
                names = ', '.join(macros[order[ref]] for ref in entry.refs)
                lines.append(f'        {{{entry.total}, {entry.index}, {entry.round}, {entry.slot}, '
                             f'{{{pointers}}}, {len(entry.refs)}}}, /*{names}*/')
            lines.append('    },')
        lines.append('};')

    lines.extend(['', f'int {local}_index_cfg[{node_count}][{slot_count}] =', '{'])
    for index, row in enumerate(framecopy):
        refs = groups.get(index)
        label = messages[order[refs[0]]].node if refs else f'index {index}: no msgs'
        lines.append(f'    {{ /*{label}*/')
        values = index_row(row, dirs.get(index), slot_count)
        for start in range(0, slot_count, node_count):
            lines.append('        ' + ', '.join(map(str, values[start:start + node_count])) + ',')
        lines.append('    },')
    lines.extend(['};', ''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    target = args.input.with_name(args.input.name.removesuffix('_input.txt') + '_output.txt')
    temporary = None
    try:
        generated = generate(args.input)
        with tempfile.NamedTemporaryFile(mode='w', encoding='ascii', newline='\n',
                                         dir=target.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(generated)
        temporary.replace(target)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(target)


if __name__ == '__main__':
    main()
