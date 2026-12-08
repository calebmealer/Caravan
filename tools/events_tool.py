"""
Converts events/events.txt into a C++ header the game is built with.

Runs automatically at the start of every `make`. If the events file has a
mistake, this stops the build and says which line to fix.
"""

import argparse
import os
import re
import sys

STATS = {
    'caps': 'caps',
    'food': 'food',
    'water': 'water',
    'ammo': 'ammo',
    'stimpaks': 'stimpaks',
    'stimpak': 'stimpaks',
    'radaway': 'radaway',
    'brahmin': 'brahmin',
    'parts': 'parts',
    'spare parts': 'parts',
    'wagon': 'wagon',
    'health': 'health',
    'days': 'days',
    'day': 'days',
    'miles': 'miles',
    'mile': 'miles',
    'hurt': 'hurt',
    'rads': 'rads',
    'rad': 'rads',
    'injured': 'injured',
    'sick': 'sick',
    'addicted': 'addicted',
}

# S.P.E.C.I.A.L. stats, usable only in "needs:", with their tags on screen
SPECIAL = {
    'strength': 'STR', 'perception': 'PER', 'endurance': 'END', 'charisma': 'CHA',
    'intelligence': 'INT', 'agility': 'AGI', 'luck': 'LCK',
}

for special_name, special_tag in list(SPECIAL.items()):
    STATS[special_name] = special_name
    STATS[special_tag.lower()] = special_name

STATS['luk'] = 'luck'

# Effects that happen to one crew member and take no number
CONDITIONS = {'injured', 'sick', 'addicted'}

NOT_NEEDABLE = {'health', 'days', 'miles', 'hurt', 'rads', 'injured', 'sick', 'addicted'}

WHERE_PRESETS = {
    'anywhere': (0, 100000),
    'california': (0, 299),
    'mojave': (300, 100000),
}

# Characters word processors like to swap in, and what the game font can show instead.
REPLACEMENTS = {
    '\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"',
    '\u2013': '-', '\u2014': ' - ', '\u2026': '...', '\u00a0': ' ',
}

MAX_EVENTS = 128
MAX_CHOICES = 4
MAX_TITLE = 24
MAX_LABEL = 26


class EventsError(Exception):
    pass


class Outcome:
    def __init__(self, chance, line):
        self.chance = chance
        self.text = ''
        self.effects = []
        self.sets = []
        self.check = None       # (stat, value) for automatic stat-check outcomes
        self.line = line


class Choice:
    def __init__(self, label, line):
        self.label = label
        self.needs = []
        self.outcomes = []
        self.line = line


class Event:
    def __init__(self, title, line):
        self.title = title
        self.line = line
        self.min_mile, self.max_mile = WHERE_PRESETS['anywhere']
        self.weight = 1
        self.once = False
        self.needs = []
        self.after = []
        self.unless = []
        self.wild = False
        self.weather = False          # waits for weather, which the GBA game doesn't have
        self.sight = False            # happens at a sight the web game stops at (explore:/camp:)
        self.scene = ''
        self.choices = []


def fail(line_number, message):
    raise EventsError('events.txt line ' + str(line_number) + ': ' + message)


def add_text(existing, new_text, new_paragraph):
    if not existing:
        return new_text

    return existing + ('\n\n' if new_paragraph else ' ') + new_text


def parse_amounts(value, line_number, signed):
    amounts = []

    for part in value.split(','):
        part = part.strip()

        if not part:
            continue

        if signed and part.lower() in STATS and STATS[part.lower()] in CONDITIONS:
            amounts.append((STATS[part.lower()], 1))
            continue

        match = re.match(r'^([a-zA-Z ]+?)\s*([+-]?\d+)$', part)

        if not match:
            example = '"ammo -20"' if signed else '"ammo 20"'
            fail(line_number, 'I couldn\'t read "' + part + '". Write it like ' + example + '.')

        name = match.group(1).strip().lower()
        number = match.group(2)

        if name not in STATS:
            fail(line_number, '"' + name + '" isn\'t something the caravan has. Use one of: ' +
                 ', '.join(sorted(set(STATS.values()))) + '.')

        stat = STATS[name]

        if stat in CONDITIONS:
            fail(line_number, 'Write "' + name + '" on its own, without a number.')

        if signed and stat in SPECIAL:
            fail(line_number, '"' + name + '" can only be used in "needs:", not in "effects:".')

        if not signed and stat in SPECIAL and not 1 <= int(number) <= 10:
            fail(line_number, 'S.P.E.C.I.A.L. stats go from 1 to 10.')

        if signed and stat == 'days':
            if number[0] == '-' or int(number) <= 0:
                fail(line_number, 'Write days as a plain number of days lost, like "days 2".')
        elif signed:
            if number[0] not in '+-':
                fail(line_number, 'Put + or - before the number in "' + part + '", like "' + name + ' -' +
                     number + '" or "' + name + ' +' + number + '".')
        else:
            if stat in NOT_NEEDABLE:
                fail(line_number, '"' + name + '" can\'t be used in "needs:".')

            if number[0] in '+-' or int(number) <= 0:
                fail(line_number, 'Write needs as a plain number above zero, like "' + name + ' 20".')

        amounts.append((stat, int(number)))

    if not amounts:
        fail(line_number, 'This line is empty after the colon.')

    return amounts


def parse_flags(value, line_number):
    flags = []

    for part in value.split(','):
        flag = part.strip().lower().replace(' ', '_')

        if not flag:
            continue

        if not re.match(r'^[a-z0-9_-]+$', flag):
            fail(line_number, 'Memory names can only use letters, numbers, and underscores, like "helped_ncr".')

        flags.append(flag)

    if not flags:
        fail(line_number, 'This line is empty after the colon.')

    return flags


def parse(text):
    events = []
    event = None
    new_paragraph = False

    for line_number, raw_line in enumerate(text.splitlines(), 1):
        for bad, good in REPLACEMENTS.items():
            raw_line = raw_line.replace(bad, good)

        line = raw_line.strip()

        if line.startswith('#'):
            continue

        if not line:
            new_paragraph = True
            continue

        paragraph_break = new_paragraph
        new_paragraph = False

        if line.startswith('==='):
            title = line.lstrip('=').strip()

            if not title:
                fail(line_number, 'The event needs a title after "===".')

            if len(title) > MAX_TITLE:
                fail(line_number, 'The title "' + title + '" is too long to fit on screen. Keep it under ' +
                     str(MAX_TITLE) + ' characters.')

            event = Event(title, line_number)
            events.append(event)
            continue

        if event is None:
            fail(line_number, 'Start each event with a title line, like "=== Raiders!".')

        started = bool(event.scene or event.choices)
        choice = event.choices[-1] if event.choices else None
        outcome = choice.outcomes[-1] if choice and choice.outcomes else None
        key_match = re.match(r'^(where|weight|needs|once|effects|sets|after|unless|wild|fight|picture|weather|explore|camp|crew|with)\s*:\s*(.*)$', line,
                             re.IGNORECASE)

        if key_match:
            key = key_match.group(1).lower()
            value = key_match.group(2).strip()

            if key in ('where', 'weight', 'once', 'after', 'unless', 'wild', 'explore', 'camp', 'crew', 'with') and started:
                fail(line_number, '"' + key + ':" must go right under the event title, before the scene.')

            if key == 'where':
                lowered = value.lower()

                if lowered in WHERE_PRESETS:
                    event.min_mile, event.max_mile = WHERE_PRESETS[lowered]
                else:
                    miles_match = re.match(r'^miles?\s+(\d+)\s*-\s*(\d+)$', lowered)

                    if not miles_match:
                        fail(line_number, 'Write "where:" as anywhere, california, mojave, or a range like '
                             '"miles 170-300".')

                    event.min_mile = int(miles_match.group(1))
                    event.max_mile = int(miles_match.group(2))

                    if event.min_mile > event.max_mile:
                        fail(line_number, 'The first mile number should be the smaller one.')

            elif key == 'weather':
                event.weather = True
            elif key in ('explore', 'camp', 'crew', 'with'):
                event.sight = True           # (the GBA game has neither sights nor a hired crew)
            elif key == 'weight':
                if not value.isdigit() or int(value) <= 0:
                    fail(line_number, 'Write "weight:" as a whole number above zero, like "weight: 2".')

                event.weight = int(value)

            elif key in ('once', 'wild'):
                if value.lower() not in ('yes', 'no'):
                    fail(line_number, 'Write "' + key + ': yes" or "' + key + ': no".')

                setattr(event, key, value.lower() == 'yes')

            elif key == 'after':
                event.after.extend(parse_flags(value, line_number))

            elif key == 'unless':
                event.unless.extend(parse_flags(value, line_number))

            elif key == 'sets':
                if not outcome:
                    fail(line_number, '"sets:" must come after an outcome line.')

                outcome.sets.extend(parse_flags(value, line_number))

            elif key == 'needs':
                if choice and not outcome and choice.label:
                    choice.needs.extend(parse_amounts(value, line_number, False))
                elif not event.choices:
                    event.needs.extend(parse_amounts(value, line_number, False))
                else:
                    fail(line_number, 'Put "needs:" right under the event title or right under a choice.')

            elif key == 'effects':
                if not outcome:
                    fail(line_number, '"effects:" must come after an outcome line (one starting with a '
                         'chance like "100%").')

                if outcome.effects:
                    fail(line_number, 'This outcome already has an "effects:" line. Put them all on one '
                         'line, separated by commas.')

                outcome.effects = parse_amounts(value, line_number, True)

            continue

        if line.startswith('>'):
            label = line[1:].strip()

            if not label:
                fail(line_number, 'Write the choice after ">".')

            if len(label) > MAX_LABEL:
                fail(line_number, 'The choice "' + label + '" is too long to fit on screen. Keep it under ' +
                     str(MAX_LABEL) + ' characters.')

            if event.choices and not event.choices[0].label:
                fail(line_number, 'This event already has outcomes without a choice. Either give every '
                     'outcome a choice above it, or remove the choices.')

            event.choices.append(Choice(label, line_number))
            continue

        check_match = re.match(r'^if\s+([a-zA-Z]+)\s+(\d+)\s*:\s*(.*)$', line, re.IGNORECASE)

        if check_match:
            stat_name = check_match.group(1).lower()

            if stat_name not in STATS or STATS[stat_name] not in SPECIAL:
                fail(line_number, 'After "if", use a S.P.E.C.I.A.L. stat, like "if perception 7:".')

            value = int(check_match.group(2))

            if not 1 <= value <= 10:
                fail(line_number, 'S.P.E.C.I.A.L. stats go from 1 to 10.')

            if not event.choices:
                event.choices.append(Choice('', line_number))

            if any(existing.check is None for existing in event.choices[-1].outcomes):
                fail(line_number, 'Put "if" outcomes before the ones with chances like "50%".')

            check_outcome = Outcome(0, line_number)
            check_outcome.check = (STATS[stat_name], value)
            check_outcome.text = check_match.group(3).strip()
            event.choices[-1].outcomes.append(check_outcome)
            continue

        outcome_match = re.match(r'^(\d+)\s*%\s*(.*)$', line)

        if outcome_match:
            if not event.choices:
                event.choices.append(Choice('', line_number))

            new_outcome = Outcome(int(outcome_match.group(1)), line_number)
            new_outcome.text = outcome_match.group(2).strip()
            event.choices[-1].outcomes.append(new_outcome)
            continue

        # Plain text: part of the scene or of the latest outcome
        if outcome:
            if outcome.effects:
                fail(line_number, 'This text comes after an "effects:" line. Move it above the effects, or '
                     'start a new outcome with a chance like "50%".')

            outcome.text = add_text(outcome.text, line, paragraph_break)
        elif choice:
            fail(line_number, 'After a choice, start the outcome with its chance, like "100% What happens."')
        else:
            event.scene = add_text(event.scene, line, paragraph_break)

    validate(events)
    # The GBA game has no weather or stops at sights, so events that wait for them are left out,
    # and so is any follow-up to one of those (nothing left in would ever set its memory)
    kept = [event for event in events if not event.weather and not event.sight]

    while True:
        remembered = {flag for event in kept for choice in event.choices for outcome in choice.outcomes for flag in outcome.sets}
        still = [event for event in kept if all(flag in remembered for flag in event.after)]
        if len(still) == len(kept):
            # (the limit is the GBA game's, so it counts only what that game gets)
            if len(kept) > MAX_EVENTS:
                raise EventsError('events.txt has ' + str(len(kept)) + ' events for the GBA game; the most it supports is ' +
                                  str(MAX_EVENTS) + '.')
            return kept
        kept = still


def validate(events):
    if not events:
        raise EventsError('events.txt has no events. Add at least one, starting with "=== Title".')


    titles = set()

    for event in events:
        if event.title.lower() in titles:
            fail(event.line, 'There are two events called "' + event.title + '". Give each a different title.')

        titles.add(event.title.lower())

        if not event.scene:
            fail(event.line, 'The event "' + event.title + '" needs some scene text.')

        if not event.choices:
            fail(event.line, 'The event "' + event.title + '" needs choices (">") or outcomes ("100% ...").')

        if len(event.choices) > MAX_CHOICES:
            fail(event.choices[MAX_CHOICES].line, 'An event can have up to ' + str(MAX_CHOICES) + ' choices.')

        if all(choice.needs for choice in event.choices):
            fail(event.line, 'Every choice in "' + event.title + '" has "needs:". Leave at least one choice '
                 'anyone can pick, so the player is never stuck.')

        for choice in event.choices:
            # Stat checks show on screen like Fallout: "[CHA 7] Talk them down"
            specials = [(stat, value) for stat, value in choice.needs if stat in SPECIAL]

            if len(specials) > 1:
                fail(choice.line, 'A choice can check only one S.P.E.C.I.A.L. stat.')

            if specials:
                stat, value = specials[0]
                choice.label = '[' + SPECIAL[stat] + ' ' + str(value) + '] ' + choice.label

                if len(choice.label) > MAX_LABEL:
                    fail(choice.line, 'With its [' + SPECIAL[stat] + ' ' + str(value) + '] tag, the choice "' +
                         choice.label + '" is too long to fit on screen. Keep the words under ' +
                         str(MAX_LABEL - 8) + ' characters.')

            if not choice.outcomes:
                fail(choice.line, 'The choice "' + choice.label + '" needs at least one outcome, like '
                     '"100% What happens."')

            if all(outcome.check for outcome in choice.outcomes):
                fail(choice.line, 'Under "' + (choice.label or event.title) + '", add at least one outcome with a '
                     'chance (like "100% ...") for when nobody passes the check.')

            total = sum(outcome.chance for outcome in choice.outcomes)

            if total != 100:
                fail(choice.line, 'The chances under "' + (choice.label or event.title) + '" add up to ' +
                     str(total) + '%. They need to add up to 100%.')

            for outcome in choice.outcomes:
                if not outcome.text:
                    fail(outcome.line, 'This outcome needs some text after the chance.')

                if outcome.check:
                    stat, value = outcome.check
                    outcome.text = '[' + SPECIAL[stat] + ' ' + str(value) + '] ' + outcome.text

    # Every memory an event waits for must be set somewhere, or it's probably misspelled
    set_flags = set()

    for event in events:
        for choice in event.choices:
            for outcome in choice.outcomes:
                set_flags.update(outcome.sets)

    for event in events:
        for flag in event.after + event.unless:
            if flag not in set_flags:
                fail(event.line, 'The event "' + event.title + '" waits for the memory "' + flag + '", but no '
                     'outcome ever sets it with "sets: ' + flag + '". Check the spelling.')


def cpp_string(text):
    escaped = text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
    return '"' + escaped + '"'


def cpp_amounts(name, amounts, lines):
    if not amounts:
        return 'bn::span<const amount>()'

    items = ', '.join('{ stat::' + stat + ', ' + str(value) + ' }' for stat, value in amounts)
    lines.append('constexpr amount ' + name + '[] = { ' + items + ' };')
    return name


def all_flags(events):
    flags = set()

    for event in events:
        for choice in event.choices:
            for outcome in choice.outcomes:
                flags.update(outcome.sets)

    return sorted(flags)


def cpp_flags(name, flags, flag_indexes, lines):
    if not flags:
        return 'bn::span<const int>()'

    lines.append('constexpr int ' + name + '[] = { ' + ', '.join(str(flag_indexes[flag]) for flag in flags) + ' };')
    return name


def generate(events):
    flags = all_flags(events)
    flag_indexes = {flag: index for index, flag in enumerate(flags)}
    lines = [
        '// Generated from events/events.txt by tools/events_tool.py. Don\'t edit this file;',
        '// edit events.txt instead.',
        '',
        '#ifndef EVENTS_DATA_H',
        '#define EVENTS_DATA_H',
        '',
        '#include "event_types.h"',
        '',
        'namespace events',
        '{',
        '',
    ]

    lines.append('// Memories: ' + (', '.join(flags) if flags else 'none'))
    lines.append('constexpr int flag_count = ' + str(max(len(flags), 1)) + ';')
    lines.append('')
    event_entries = []

    for event_index, event in enumerate(events):
        prefix = 'e' + str(event_index)
        lines.append('// ' + event.title)
        choice_entries = []

        for choice_index, choice in enumerate(event.choices):
            choice_prefix = prefix + '_c' + str(choice_index)
            outcome_entries = []

            for outcome_index, outcome in enumerate(choice.outcomes):
                outcome_prefix = choice_prefix + '_o' + str(outcome_index)
                effects = cpp_amounts(outcome_prefix + '_effects', outcome.effects, lines)
                sets = cpp_flags(outcome_prefix + '_sets', outcome.sets, flag_indexes, lines)
                check_stat = 'stat::' + outcome.check[0] if outcome.check else 'stat::caps'
                check_value = str(outcome.check[1]) if outcome.check else '0'
                outcome_entries.append('    { ' + str(outcome.chance) + ', ' + cpp_string(outcome.text) + ', ' +
                                       effects + ', ' + sets + ', ' + check_stat + ', ' + check_value + ' },')

            lines.append('constexpr outcome ' + choice_prefix + '_outcomes[] = {')
            lines.extend(outcome_entries)
            lines.append('};')

            needs = cpp_amounts(choice_prefix + '_needs', choice.needs, lines)
            choice_entries.append('    { ' + cpp_string(choice.label) + ', ' + needs + ', ' + choice_prefix +
                                  '_outcomes },')

        lines.append('constexpr choice ' + prefix + '_choices[] = {')
        lines.extend(choice_entries)
        lines.append('};')

        needs = cpp_amounts(prefix + '_needs', event.needs, lines)
        after = cpp_flags(prefix + '_after', event.after, flag_indexes, lines)
        unless = cpp_flags(prefix + '_unless', event.unless, flag_indexes, lines)
        lines.append('')
        event_entries.append('    { ' + cpp_string(event.title) + ', ' + cpp_string(event.scene) + ', ' +
                             str(event.weight) + ', ' + str(event.min_mile) + ', ' + str(event.max_mile) + ', ' +
                             ('true' if event.once else 'false') + ', ' + needs + ', ' + prefix + '_choices, ' +
                             after + ', ' + unless + ', ' + ('true' if event.wild else 'false') + ' },')

    lines.append('constexpr event all[] = {')
    lines.extend(event_entries)
    lines.append('};')
    lines.append('')
    lines.append('constexpr int count = ' + str(len(events)) + ';')
    lines.append('')
    lines.append('}')
    lines.append('')
    lines.append('#endif')
    lines.append('')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='Converts events.txt into game data')
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()

    with open(args.input, 'r', encoding='utf-8') as input_file:
        text = input_file.read()

    try:
        events = parse(text)
    except EventsError as error:
        sys.stderr.write('\n*** Problem in the events file ***\n' + str(error) + '\n\n')
        sys.exit(1)

    output = generate(events)
    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    # Only rewrite when something changed, so the game doesn't rebuild for nothing
    if os.path.exists(args.output):
        with open(args.output, 'r', encoding='utf-8') as output_file:
            if output_file.read() == output:
                return

    with open(args.output, 'w', encoding='utf-8') as output_file:
        output_file.write(output)

    print('Events: ' + str(len(events)) + ' loaded from ' + os.path.basename(args.input))


if __name__ == '__main__':
    main()
