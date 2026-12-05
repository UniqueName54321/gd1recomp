#include "level_abi.h"

#define GD10_AUDIO_FILE(name,text) \
    static const char name[] __attribute__((section(".gd_init_audio_" #name)))=text
GD10_AUDIO_FILE(backOnTrack,"BackOnTrack.mp3");
GD10_AUDIO_FILE(baseAfterBase,"BaseAfterBase.mp3");
GD10_AUDIO_FILE(cantLetGo,"CantLetGo.mp3");
GD10_AUDIO_FILE(cycles,"Cycles.mp3");
GD10_AUDIO_FILE(dryOut,"DryOut.mp3");
GD10_AUDIO_FILE(polargeist,"Polargeist.mp3");
GD10_AUDIO_FILE(stereoMadness,"StereoMadness.mp3");
GD10_AUDIO_FILE(xStep,"xStep.mp3");
GD10_AUDIO_FILE(jumper,"Jumper.mp3");
GD10_AUDIO_FILE(timeMachine,"TimeMachine.mp3");
#undef GD10_AUDIO_FILE

// Track effect data come from the caller's pinned APK. Symbols below are
// mere external asset references, not included note charts or fixtures.
extern "C" {
#define GD10_CHART(name) extern const char gd10_chart_##name[] __attribute__((visibility("hidden")))
GD10_CHART(backOnTrack);
GD10_CHART(stereoMadness);
GD10_CHART(polargeist);
GD10_CHART(dryOut);
GD10_CHART(baseAfterBase);
GD10_CHART(cantLetGo);
GD10_CHART(timeMachine);
GD10_CHART(jumper);
GD10_CHART(cycles);
GD10_CHART(empty);
#undef GD10_CHART
}

class LevelTools {
public:
    static const char* getAudioFileName(int);
    static std::string getAudioString(int);
};
const char* LevelTools::getAudioFileName(int track) {
    switch (track) {
    case 1: return backOnTrack;
    case 4: return baseAfterBase;
    case 5: return cantLetGo;
    case 8: return cycles;
    case 3: return dryOut;
    case 2: return polargeist;
    case 0: return stereoMadness;
    case 9: return xStep;
    case 6: return jumper;
    case 7: return timeMachine;
    default: return backOnTrack;
    }
}

std::string LevelTools::getAudioString(int track) {
    switch (track) {
    case 1: return std::string(gd10_chart_backOnTrack);
    case 0: return std::string(gd10_chart_stereoMadness);
    case 2: return std::string(gd10_chart_polargeist);
    case 3: return std::string(gd10_chart_dryOut);
    case 4: return std::string(gd10_chart_baseAfterBase);
    case 5: return std::string(gd10_chart_cantLetGo);
    case 9: return std::string(gd10_chart_timeMachine);
    case 8: return std::string(gd10_chart_jumper);
    case 6: return std::string(gd10_chart_cycles);
    default: return std::string(gd10_chart_empty);
    }
}
