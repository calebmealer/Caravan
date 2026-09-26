#include "calendar.h"

#include "game_rules.h"
#include "game_text.h"

date date_on(int journey_day)
{
    constexpr int month_lengths[] = { 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 };
    date result = { rules::start_year, rules::start_month, rules::start_day };

    for(int day = 1; day < journey_day; ++day)
    {
        ++result.day;

        if(result.day > month_lengths[result.month - 1])
        {
            result.day = 1;
            ++result.month;

            if(result.month > 12)
            {
                result.month = 1;
                ++result.year;
            }
        }
    }

    return result;
}

bn::string<16> date_text(int journey_day)
{
    date today = date_on(journey_day);
    bn::string<16> result(text::month_names[today.month - 1]);
    result.push_back(' ');
    result.append(bn::to_string<4>(today.day));
    result.append(", ");
    result.append(bn::to_string<6>(today.year));
    return result;
}
