#ifndef GD10_PLAY_RESET_ABI_H
#define GD10_PLAY_RESET_ABI_H

#include "vslots.h"

// Partial Android ARM layout views for the PlayLayer reset translation unit.
// These do not substitute for full declarations when linking a runnable game.
namespace cocos2d {
class CCPoint {
    unsigned char _base[24];
public:
    float x, y;
    CCPoint(float,float);
    ~CCPoint();
};
class CCSize {
    unsigned char _base[24];
public:
    float width, height;
    ~CCSize();
};
class CCObject {
public:
    void retain();
    void release();
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCSize getWinSize();
};
struct ccArray {
    unsigned num, max;
    CCObject** arr;
};
class CCArray : public CCObject {
    unsigned char _base[24];
public:
    ccArray* data;
    static CCArray* create();
    unsigned count();
    CCObject* objectAtIndex(unsigned);
    void addObject(CCObject*);
};
struct _ccColor3B { unsigned char r,g,b; };
class CCString {
public:
    static CCString* createWithFormat(const char*,...);
    const char* getCString() const;
};
class CCNode {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    CELL(1,2)
    virtual void setPosition(const CCPoint&);
    void stopActionByTag(int);
};
class CCLabelBMFont {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    CELL(5,0)
    CELL(5,1)
    CELL(5,2)
    CELL(5,3)
    virtual void setString(const char*);
};
}

namespace CocosDenshion {
class SimpleAudioEngine {
public:
    static SimpleAudioEngine* sharedEngine();
    bool isBackgroundMusicPlaying();
    void playBackgroundMusic(const char*,bool);
    void setBackgroundMusicTime(float);
    void pauseBackgroundMusic();
    void resumeBackgroundMusic();
    void rewindBackgroundMusic();
};
}
class UILayer {
public:
    void enableMenu();
    void toggleCheckpointsMenu(bool);
};
class AudioEffectsLayer {
public:
    void resetAudioVars();
};
class GameStatsManager {
public:
    static GameStatsManager* sharedState();
    void incrementStat(const char*);
};
class LevelTools {
public:
    static const char* getAudioFileName(int);
};
class GameObject {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
    CELL(1,3)
    CELL(1,4)
    CELL(1,5)
    CELL(1,6)
    CELL(1,7)
    CELL(1,8)
    CELL(1,9)
    CELL(1,a)
    CELL(1,b)
    CELL(1,c)
    CELL(1,d)
    CELL(1,e)
    CELL(1,f)
    ROW(2)
    ROW(3)
    ROW(4)
    ROW(5)
    CELL(6,0)
    CELL(6,1)
    CELL(6,2)
    CELL(6,3)
    CELL(6,4)
    CELL(6,5)
    CELL(6,6)
    CELL(6,7)
    CELL(6,8)
    CELL(6,9)
    CELL(6,a)
    CELL(6,b)
    CELL(6,c)
    CELL(6,d)
    virtual void resetObject();
    CELL(6,f)
    ROW(7)
    ROW(8)
    CELL(9,0)
    CELL(9,1)
    CELL(9,2)
    CELL(9,3)
    virtual float getSpawnXPos() const;
    CELL(9,5)
    CELL(9,6)
    virtual void setEnterEffect(int);
};
class PlayerObject : public GameObject {};
class LevelSettingsObject {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    CELL(4,0)
    CELL(4,1)
    CELL(4,2)
    CELL(4,3)
    CELL(4,4)
    CELL(4,5)
    CELL(4,6)
    CELL(4,7)
    CELL(4,8)
    CELL(4,9)
    virtual cocos2d::_ccColor3B getStartBGColor() const;
    CELL(4,b)
    virtual cocos2d::_ccColor3B getStartGColor() const;
};
class GJGameLevel {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    CELL(5,0)
    CELL(5,1)
    CELL(5,2)
    CELL(5,3)
    CELL(5,4)
    CELL(5,5)
    CELL(5,6)
    CELL(5,7)
    virtual int getAudioTrack() const;
    CELL(5,9)
    CELL(5,a)
    CELL(5,b)
    CELL(5,c)
    CELL(5,d)
    CELL(5,e)
    CELL(5,f)
    CELL(6,0)
    CELL(6,1)
    CELL(6,2)
    CELL(6,3)
    CELL(6,4)
    CELL(6,5)
    CELL(6,6)
    CELL(6,7)
    CELL(6,8)
    CELL(6,9)
    CELL(6,a)
    CELL(6,b)
    virtual int getAttempts() const;
    virtual void setAttempts(int);
};
class PlayLayer {
    unsigned char _base[0x148];
    LevelSettingsObject* settings;
    unsigned char _14c[4];
    cocos2d::CCArray* checkpoints;
    int activeEnterEffect;
    unsigned char _158[0x194-0x158];
    cocos2d::CCArray *spawnTriggers, *spawnObjects, *allLevelObjects;
    unsigned char _1a0[8];
    AudioEffectsLayer* audioEffects;
    unsigned char _1ac[8];
    bool freezeMovement, canMove, tweeningX, tweeningY;
    unsigned char _1b8[0x1d4-0x1b8];
    cocos2d::CCLabelBMFont* attemptLabel;
    bool shakingCamera;
    unsigned char _1d9[7];
    bool audioPaused;
    unsigned char _1e1[3];
    unsigned char _1e4[4];
    UILayer* ui;
    PlayerObject* player;
    GJGameLevel* level;
    unsigned char _1f4[0x20c-0x1f4];
    float cameraX, cameraY;
    bool hasStartMarker, practiceMode;
    unsigned char _216[0x227-0x216];
    bool started;
    unsigned char _228[0x248-0x228];
    int attempts, jumps;
    float elapsed;
public:
    void fullReset();
    void resetLevel();
    void stopCameraShake();
    void updateAttempts();
    void togglePracticeMode(bool);
    void removeLastCheckpoint();
    void toggleGlitter(bool);
    void animateOutGround(bool);
    void updateCamera(float);
    void updateVisibility();
    void tintBackground(cocos2d::_ccColor3B,float);
    void tintGround(cocos2d::_ccColor3B,float);
    void loadLastCheckpoint();
};
#endif
