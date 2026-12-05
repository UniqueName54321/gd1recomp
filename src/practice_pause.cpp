#include "vslots.h"

// Only the slots used by the pause and resume transitions are declared.
namespace cocos2d {
struct CCPoint {
    unsigned char prefix[24];
    float x,y;
};
class CCNode {
public:
    ROW(0) ROW(1)
    CELL(2,0) CELL(2,1) CELL(2,2)
    virtual CCNode* getParent();
    CELL(2,4) CELL(2,5) CELL(2,6) CELL(2,7)
    CELL(2,8) CELL(2,9) CELL(2,a) CELL(2,b) CELL(2,c) CELL(2,d) CELL(2,e) CELL(2,f)
    CELL(3,0) CELL(3,1) CELL(3,2) CELL(3,3) CELL(3,4)
    virtual void onEnter();
    CELL(3,6)
    virtual void onExit();
    CELL(3,8) CELL(3,9) CELL(3,a) CELL(3,b)
    virtual void addChild(CCNode*,int);
};
}
namespace CocosDenshion {
class SimpleAudioEngine {
public:
    static SimpleAudioEngine* sharedEngine();
    void pauseAllEffects();
    void pauseBackgroundMusic();
    void resumeAllEffects();
    void resumeBackgroundMusic();
    bool isBackgroundMusicPlaying();
    void playBackgroundMusic(const char*,bool);
    void setBackgroundMusicTime(float);
};
}
class PauseLayer : public cocos2d::CCNode {
public:
    static PauseLayer* create();
};
class PlayerObject {
public:
    ROW(0)
    CELL(1,0) CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
};
class GJGameLevel {
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5)
    CELL(5,6) CELL(5,7)
    virtual int getAudioTrack() const;
};
class AppDelegate {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4)
    CELL(0,5) CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9)
    virtual bool getPaused() const;
    virtual void setPaused(bool);
    static AppDelegate* get();
};
class LevelTools {
public:
    static const char* getAudioFileName(int);
};
class PlayLayer : public cocos2d::CCNode {
    unsigned char prefix[0x1e0-4];
    bool completed;
    unsigned char beforePlayer[0x1ec-0x1e1];
    PlayerObject* player;
    GJGameLevel* level;
    unsigned char beforeModes[0x214-0x1f4];
    bool hasStartMarker;
    bool practiceMode;
public:
    void pauseGame();
    void resume();
};
using CocosDenshion::SimpleAudioEngine;

void PlayLayer::pauseGame() {
    if (completed) return;
    if (!AppDelegate::get()->getPaused()) {
        SimpleAudioEngine::sharedEngine()->pauseAllEffects();
        SimpleAudioEngine::sharedEngine()->pauseBackgroundMusic();
        PauseLayer* layer=PauseLayer::create();
        getParent()->addChild(layer,10);
        onExit();
    }
}

void PlayLayer::resume() {
    if (!AppDelegate::get()->getPaused()) return;
    AppDelegate::get()->setPaused(false);
    onEnter();
    SimpleAudioEngine::sharedEngine()->resumeAllEffects();
    if (!practiceMode || hasStartMarker) {
        if (player->getPosition().x>0.0f) {
            if (!SimpleAudioEngine::sharedEngine()->isBackgroundMusicPlaying())
                SimpleAudioEngine::sharedEngine()->playBackgroundMusic(LevelTools::getAudioFileName(level->getAudioTrack()),false);
            float time=player->getPosition().x/311.580108642578125f;
            SimpleAudioEngine::sharedEngine()->setBackgroundMusicTime(time);
            SimpleAudioEngine::sharedEngine()->resumeBackgroundMusic();
        }
    } else {
        SimpleAudioEngine::sharedEngine()->resumeBackgroundMusic();
    }
}
