// Recovered from the music tempo dispatch in the supplied ARM build.
class LevelTools {
public:
    static int getAudioBPM(int track);
};
int LevelTools::getAudioBPM(int track) {
    switch (track) {
    case 1: return 142;
    case 4: return 142;
    case 5: return 170;
    case 8: return 140;
    case 3: return 145;
    case 2: return 163;
    case 0: return 160;
    case 9: return 130;
    case 6: return 178;
    default: return 130;
    }
}
