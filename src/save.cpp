#include "save.h"

#include "bn_sram.h"
#include "bn_array.h"

namespace save
{

namespace
{
    // Change this when the saved data changes shape, so old saves are ignored
    // instead of loading as garbage.
    constexpr int version = 1;

    constexpr bn::array<char, 8> magic = { 'C', 'A', 'R', 'A', 'V', 'A', 'N', '!' };

    struct save_data
    {
        bn::array<char, 8> magic;
        int version;
        int size;
        caravan state;
    };

    bool valid(const save_data& data)
    {
        return data.magic == magic && data.version == version && data.size == int(sizeof(caravan));
    }
}

bool load(caravan& state)
{
    static save_data data;
    bn::sram::read(data);

    if(! valid(data))
    {
        return false;
    }

    state = data.state;
    return true;
}

void store(const caravan& state)
{
    static save_data data;
    data.magic = magic;
    data.version = version;
    data.size = sizeof(caravan);
    data.state = state;
    bn::sram::write(data);
}

void erase()
{
    bn::array<char, 8> blank = {};
    bn::sram::write(blank);
}

bool exists()
{
    static save_data data;
    bn::sram::read(data);
    return valid(data);
}

}
