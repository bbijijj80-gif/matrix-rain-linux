#include <math.h>

#ifdef _WIN32
__declspec(dllexport)
#endif
double wave_offset(int frame, int column) {
    return 17.0 * sin(frame * 0.09 + column * 0.36);
}
