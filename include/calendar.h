/*
 * The date on the trail. The journey's start date is in game_rules.h.
 */

#ifndef CALENDAR_H
#define CALENDAR_H

#include "bn_string.h"

struct date
{
    int year;
    int month;      // 1 to 12
    int day;        // 1 to 31
};

// The date on a given day of the journey (day 1 is the start date).
date date_on(int journey_day);

// "Sep 15, 2281"
bn::string<16> date_text(int journey_day);

#endif
