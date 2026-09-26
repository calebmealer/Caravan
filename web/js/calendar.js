// The date on the trail. The start date is in data/rules.js.

import * as rules from '../data/rules.js';
import * as text from '../data/text.js';

const monthLengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

// The date on a given day of the journey (day 1 is the start date)
export function dateOn(journeyDay) {
    const date = { year: rules.startYear, month: rules.startMonth, day: rules.startDay };

    for (let day = 1; day < journeyDay; ++day) {
        ++date.day;

        if (date.day > monthLengths[date.month - 1]) {
            date.day = 1;
            ++date.month;

            if (date.month > 12) {
                date.month = 1;
                ++date.year;
            }
        }
    }

    return date;
}

// "Sep 15, 2281"
export function dateText(journeyDay) {
    const date = dateOn(journeyDay);
    return `${text.monthNames[date.month - 1]} ${date.day}, ${date.year}`;
}
